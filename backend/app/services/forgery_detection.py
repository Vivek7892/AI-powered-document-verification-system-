import cv2
import numpy as np
from PIL import Image
import io
from typing import Dict, Tuple
import os

class ForgeryDetection:
    
    @staticmethod
    def error_level_analysis(image_path: str, quality: int = 90) -> Tuple[np.ndarray, float]:
        """
        Error Level Analysis (ELA) - Detects JPEG compression inconsistencies
        Returns ELA image and anomaly score
        """
        # Load original image
        img = Image.open(image_path)
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Save with specified quality
        temp_buffer = io.BytesIO()
        img.save(temp_buffer, format='JPEG', quality=quality)
        temp_buffer.seek(0)
        
        # Reload compressed image
        compressed_img = Image.open(temp_buffer)
        
        # Calculate difference
        original_array = np.array(img).astype(np.float32)
        compressed_array = np.array(compressed_img).astype(np.float32)
        
        # ELA = difference between original and compressed
        ela_image = np.abs(original_array - compressed_array)
        
        # Enhance for visualization
        ela_enhanced = np.clip(ela_image * 10, 0, 255).astype(np.uint8)
        
        # Calculate anomaly score (higher = more suspicious)
        anomaly_score = float(np.mean(ela_image) / 255.0)
        
        return ela_enhanced, anomaly_score
    
    @staticmethod
    def detect_edge_inconsistency(image_path: str) -> Tuple[float, np.ndarray]:
        """
        Detect edge inconsistencies that indicate tampering
        Returns inconsistency score and edge map
        """
        # Read image
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Canny edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Divide image into blocks
        h, w = edges.shape
        block_size = 32
        edge_densities = []
        
        for i in range(0, h - block_size, block_size):
            for j in range(0, w - block_size, block_size):
                block = edges[i:i+block_size, j:j+block_size]
                density = float(np.sum(block) / (block_size * block_size * 255))
                edge_densities.append(density)
        
        # Calculate variance in edge density (high variance = suspicious)
        if len(edge_densities) > 0:
            edge_variance = float(np.var(edge_densities))
            inconsistency_score = float(min(edge_variance * 100, 1.0))
        else:
            inconsistency_score = 0.0
        
        return inconsistency_score, edges
    
    @staticmethod
    def detect_noise_variance(image_path: str) -> float:
        """
        Detect noise variance inconsistencies across image regions
        Returns noise variance score
        """
        # Read image
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to get noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        noise = cv2.absdiff(gray, blurred)
        
        # Divide into blocks and calculate noise variance
        h, w = noise.shape
        block_size = 64
        noise_variances = []
        
        for i in range(0, h - block_size, block_size):
            for j in range(0, w - block_size, block_size):
                block = noise[i:i+block_size, j:j+block_size]
                variance = float(np.var(block))
                noise_variances.append(variance)
        
        # Calculate variance of variances (inconsistent noise = tampering)
        if len(noise_variances) > 1:
            variance_of_variance = float(np.var(noise_variances))
            # Normalize score
            noise_score = float(min(variance_of_variance / 1000.0, 1.0))
        else:
            noise_score = 0.0
        
        return noise_score
    
    @staticmethod
    def detect_copy_paste(image_path: str) -> Tuple[float, list]:
        """
        Detect copy-paste regions using feature matching
        Returns similarity score and matched regions
        """
        # Read image
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Divide image into overlapping blocks
        h, w = gray.shape
        block_size = 64
        stride = 32
        blocks = []
        positions = []
        
        for i in range(0, h - block_size, stride):
            for j in range(0, w - block_size, stride):
                block = gray[i:i+block_size, j:j+block_size]
                blocks.append(block)
                positions.append((int(i), int(j)))
        
        # Find similar blocks using correlation
        similar_regions = []
        threshold = 0.95
        
        for idx1 in range(len(blocks)):
            for idx2 in range(idx1 + 1, len(blocks)):
                # Skip adjacent blocks
                pos1, pos2 = positions[idx1], positions[idx2]
                if abs(pos1[0] - pos2[0]) < block_size and abs(pos1[1] - pos2[1]) < block_size:
                    continue
                
                # Calculate correlation
                correlation = cv2.matchTemplate(blocks[idx1], blocks[idx2], cv2.TM_CCOEFF_NORMED)
                if float(correlation[0][0]) > threshold:
                    similar_regions.append({
                        "region1": pos1,
                        "region2": pos2,
                        "similarity": float(correlation[0][0])
                    })
        
        # Calculate copy-paste score
        copy_paste_score = float(min(len(similar_regions) / 10.0, 1.0))
        
        return copy_paste_score, similar_regions
    
    @staticmethod
    def detect_metadata_inconsistency(image_path: str) -> Dict:
        """
        Check image metadata for signs of editing
        """
        try:
            img = Image.open(image_path)
            exif_data = img._getexif() if hasattr(img, '_getexif') else None
            
            metadata_flags = {
                "has_exif": exif_data is not None,
                "software_edited": False,
                "suspicious": False
            }
            
            if exif_data:
                # Check for editing software tags
                software_tags = [0x0131, 0x013B]  # Software, Artist
                for tag in software_tags:
                    if tag in exif_data:
                        software = str(exif_data[tag]).lower()
                        if any(editor in software for editor in ['photoshop', 'gimp', 'paint', 'editor']):
                            metadata_flags["software_edited"] = True
                            metadata_flags["suspicious"] = True
            
            return metadata_flags
        except:
            return {"has_exif": False, "software_edited": False, "suspicious": False}
    
    @staticmethod
    def analyze_document(image_path: str) -> Dict:
        """
        Complete forgery detection analysis
        Returns comprehensive tampering report
        """
        # Convert PDF to image if needed
        if image_path.lower().endswith('.pdf'):
            # For PDF, convert first page to image
            try:
                import fitz
                doc = fitz.open(image_path)
                page = doc[0]
                pix = page.get_pixmap()
                img_path = image_path.replace('.pdf', '_temp.png')
                pix.save(img_path)
                doc.close()
                image_path = img_path
            except:
                return {
                    "tampered": False,
                    "confidence_score": 0.0,
                    "error": "PDF conversion failed"
                }
        
        # Run all detection methods
        ela_image, ela_score = ForgeryDetection.error_level_analysis(image_path)
        edge_score, edge_map = ForgeryDetection.detect_edge_inconsistency(image_path)
        noise_score = ForgeryDetection.detect_noise_variance(image_path)
        copy_paste_score, similar_regions = ForgeryDetection.detect_copy_paste(image_path)
        metadata_flags = ForgeryDetection.detect_metadata_inconsistency(image_path)
        
        # Calculate weighted confidence score
        weights = {
            'ela': 0.35,
            'edge': 0.25,
            'noise': 0.20,
            'copy_paste': 0.15,
            'metadata': 0.05
        }
        
        confidence_score = (
            float(ela_score) * weights['ela'] +
            float(edge_score) * weights['edge'] +
            float(noise_score) * weights['noise'] +
            float(copy_paste_score) * weights['copy_paste'] +
            (0.5 if metadata_flags['suspicious'] else 0.0) * weights['metadata']
        )
        
        # Determine if tampered (threshold: 0.3)
        tampered = bool(confidence_score > 0.3)
        
        # Clean up temp file if created
        if '_temp.png' in image_path:
            try:
                os.remove(image_path)
            except:
                pass
        
        # Convert all NumPy types to Python native types
        return {
            "tampered": tampered,
            "confidence_score": round(float(confidence_score), 3),
            "risk_level": "high" if confidence_score > 0.6 else "medium" if confidence_score > 0.3 else "low",
            "analysis": {
                "ela_score": round(float(ela_score), 3),
                "edge_inconsistency": round(float(edge_score), 3),
                "noise_variance": round(float(noise_score), 3),
                "copy_paste_detected": bool(copy_paste_score > 0.5),
                "copy_paste_regions": int(len(similar_regions)),
                "metadata_suspicious": bool(metadata_flags['suspicious'])
            },
            "details": {
                "ela_anomaly": "High" if ela_score > 0.4 else "Medium" if ela_score > 0.2 else "Low",
                "edge_consistency": "Poor" if edge_score > 0.5 else "Fair" if edge_score > 0.3 else "Good",
                "noise_pattern": "Inconsistent" if noise_score > 0.5 else "Consistent",
                "similar_regions_found": [
                    {
                        "region1": (int(r["region1"][0]), int(r["region1"][1])),
                        "region2": (int(r["region2"][0]), int(r["region2"][1])),
                        "similarity": float(r["similarity"])
                    }
                    for r in similar_regions[:5]
                ] if similar_regions else []
            }
        }
