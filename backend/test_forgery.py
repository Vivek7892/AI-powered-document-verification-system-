"""
Test Forgery Detection System
Run: python test_forgery.py <image_path>
"""

import sys
sys.path.append('app')

from services.forgery_detection import ForgeryDetection
import json

def test_forgery_detection(image_path):
    print("=" * 60)
    print("FORGERY DETECTION ANALYSIS")
    print("=" * 60)
    print(f"Analyzing: {image_path}\n")
    
    # Run complete analysis
    result = ForgeryDetection.analyze_document(image_path)
    
    # Display results
    print(f"🔍 TAMPERED: {result['tampered']}")
    print(f"📊 CONFIDENCE SCORE: {result['confidence_score']}")
    print(f"⚠️  RISK LEVEL: {result['risk_level'].upper()}")
    print()
    
    print("=" * 60)
    print("DETAILED ANALYSIS")
    print("=" * 60)
    
    analysis = result['analysis']
    print(f"ELA Score:              {analysis['ela_score']}")
    print(f"Edge Inconsistency:     {analysis['edge_inconsistency']}")
    print(f"Noise Variance:         {analysis['noise_variance']}")
    print(f"Copy-Paste Detected:    {analysis['copy_paste_detected']}")
    print(f"Copy-Paste Regions:     {analysis['copy_paste_regions']}")
    print(f"Metadata Suspicious:    {analysis['metadata_suspicious']}")
    print()
    
    print("=" * 60)
    print("INTERPRETATION")
    print("=" * 60)
    
    details = result['details']
    print(f"ELA Anomaly:       {details['ela_anomaly']}")
    print(f"Edge Consistency:  {details['edge_consistency']}")
    print(f"Noise Pattern:     {details['noise_pattern']}")
    print()
    
    if details['similar_regions_found']:
        print(f"Similar Regions Found: {len(details['similar_regions_found'])}")
        for i, region in enumerate(details['similar_regions_found'][:3], 1):
            print(f"  Region {i}: {region}")
    
    print()
    print("=" * 60)
    print("VERDICT")
    print("=" * 60)
    
    if result['tampered']:
        print("⚠️  WARNING: Document appears to be TAMPERED")
        print(f"   Confidence: {result['confidence_score'] * 100:.1f}%")
        print("   Recommendation: REJECT or REQUEST ORIGINAL")
    else:
        print("✅ Document appears to be AUTHENTIC")
        print(f"   Confidence: {(1 - result['confidence_score']) * 100:.1f}%")
        print("   Recommendation: PROCEED with verification")
    
    print()
    print("=" * 60)
    
    # Save full report
    with open('forgery_report.json', 'w') as f:
        json.dump(result, f, indent=2)
    print("📄 Full report saved to: forgery_report.json")
    print("=" * 60)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_forgery.py <image_path>")
        print("Example: python test_forgery.py uploads/document.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    try:
        test_forgery_detection(image_path)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
