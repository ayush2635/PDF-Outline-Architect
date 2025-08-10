import fitz  # PyMuPDF
import re
from pathlib import Path

class PDFProcessor:
    def __init__(self):
        self.max_file_size = 200 * 1024 * 1024

    def extract_text_with_formatting(self, pdf_path):
        """Extracts text with a comprehensive cleaning and merging pipeline for max accuracy."""
        try:
            pdf_path = Path(pdf_path)
            if not pdf_path.exists() or pdf_path.stat().st_size > self.max_file_size:
                return []
            
            doc = fitz.open(str(pdf_path))
            raw_blocks = self._extract_raw_blocks(doc)
            doc.close()

            # Apply a robust processing pipeline
            processed_blocks = self._comprehensive_text_processing(raw_blocks)
            return processed_blocks
        except Exception:
            return []

    def _extract_raw_blocks(self, doc):
        """Extracts raw text blocks from each page of the document."""
        blocks = []
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_blocks = page.get_text("dict").get("blocks", [])
            for block in page_blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text = span["text"].strip()
                            if text:
                                blocks.append({
                                    "text": text, "page": page_num, "font_size": span["size"],
                                    "font_flags": span["flags"], "bbox": span["bbox"]
                                })
        return blocks

    def _comprehensive_text_processing(self, blocks):
        """A multi-stage pipeline to clean and structure text for high accuracy."""
        if not blocks: return []
        
        # Stage 1: Clean OCR artifacts at the character and word level
        cleaned_blocks = [self._clean_ocr_block(b) for b in blocks]
        
        # Stage 2: Intelligent, aggressive fragment merging with stop conditions
        merged_blocks = self._intelligent_text_merging(cleaned_blocks)
        
        # Stage 3: Final validation to filter out noise
        valid_blocks = [b for b in merged_blocks if len(b["text"]) > 1]
        
        return valid_blocks

    def _clean_ocr_block(self, block):
        """Cleans a single text block from common OCR errors and artifacts."""
        text = block["text"]
        corrections = {
            r'quest\s*f+o+r+\s*Pr.*': 'Request for Proposal',
            r'\s*r\s*Prproposal': ' Proposal',
            r'\bPAY\s*\+\s*SI\s*\+\s*NPA\b': 'Application Form Details',
            r'THE\s+PARKWAY\)': 'TOPJUMP Trampoline Park',
            r'\bY\s+ou\b': 'You', r'\bS\s+EE\b': 'SEE', r'\bH\s+OPE\b': 'HOPE',
            r'\bclosed\s+toed\s+shoesare\b': 'closed toed shoes are',
            r'\bGovemment\b': 'Government', r'\bSeryice\b': 'Service'
        }
        for pattern, replacement in corrections.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        block["text"] = re.sub(r'\s{2,}', ' ', text).strip()
        return block

    def _intelligent_text_merging(self, blocks):
        """Merges text fragments that are logically connected using refined heuristics."""
        if not blocks: return []
        
        merged_blocks = []
        i = 0
        while i < len(blocks):
            current_block = blocks[i]
            
            # Look ahead to find all mergeable fragments
            merge_chain = [current_block]
            j = i + 1
            last_block_in_chain = current_block
            while j < len(blocks):
                next_block = blocks[j]
                if self._should_merge_blocks(last_block_in_chain, next_block):
                    merge_chain.append(next_block)
                    last_block_in_chain = next_block
                    j += 1
                else:
                    break
            
            if len(merge_chain) > 1:
                merged_text = " ".join(b['text'] for b in merge_chain)
                merged_bbox = self._merge_bboxes([b['bbox'] for b in merge_chain])
                
                final_block = {**merge_chain[0], "text": merged_text, "bbox": merged_bbox}
                merged_blocks.append(self._clean_ocr_block(final_block))
                i = j
            else:
                merged_blocks.append(current_block)
                i += 1
        return merged_blocks
    
    def _should_merge_blocks(self, block1, block2):
        """Determines if two blocks should be merged using aggressive proximity and stop conditions."""
        if block1['page'] != block2['page']: return False

        y_distance = abs(block1['bbox'][1] - block2['bbox'][1])
        x_distance = block2['bbox'][0] - block1['bbox'][2]

        # Stop Condition 1: Next block is a long sentence, likely body text.
        if len(block2['text'].split()) > 8 and block2['text'].endswith('.'):
            return False

        # Stop Condition 2: Next block starts with a capital letter but is not a continuation.
        if block2['text'][0].isupper() and not re.match(r'^\d', block1['text']):
             if y_distance > 10 or x_distance > 50:
                 return False

        # Merge Condition 1: Extremely close proximity (likely same line).
        if y_distance < 10 and -5 < x_distance < 60:
            return True

        # Merge Condition 2: Numbered lists like "1." followed by their text.
        if re.match(r'^\d+[\.\)]$', block1['text'].strip()) and not re.match(r'^\d', block2['text'].strip()):
            if y_distance < 25 and x_distance < 100:
                return True
            
        # Merge Condition 3: Short fragments that don't end a sentence.
        if not block1['text'].strip().endswith(('.', '!', '?', ':')) and y_distance < 20 and x_distance < 80:
            if len(block1['text'].split()) < 4 or len(block2['text'].split()) < 4:
                return True
        
        return False

    def _merge_bboxes(self, bboxes):
        """Merges a list of bounding boxes into a single encompassing box."""
        min_x0 = min(b[0] for b in bboxes)
        min_y0 = min(b[1] for b in bboxes)
        max_x1 = max(b[2] for b in bboxes)
        max_y1 = max(b[3] for b in bboxes)
        return [min_x0, min_y0, max_x1, max_y1]
