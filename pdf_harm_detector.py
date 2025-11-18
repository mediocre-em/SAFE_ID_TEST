"""
SAFE PDF Harm Pattern Detector
Processes case law PDFs to detect harm patterns using multi-dimensional model
"""

import fitz  # PyMuPDF
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import json

# Import our new model
from SAFE_Harm_Pattern_Schema_v1 import *
from SAFE_Query_System import HarmPatternDatabase
from SAFE_Core_Patterns import all_patterns


class PDFHarmPatternDetector:
    """
    Detect harm patterns in case law PDFs using multi-dimensional model
    """
    
    def __init__(self, pattern_database: HarmPatternDatabase):
        self.db = pattern_database
        
        # Australian court patterns
        self.court_patterns = {
            'High Court of Australia': RelationshipType.INTIMATE_PARTNER,  # Default, refine by content
            'Federal Court of Australia': RelationshipType.WORKPLACE_SUPERIOR,
            'Family Court': RelationshipType.INTIMATE_PARTNER,
            'Supreme Court': RelationshipType.INTIMATE_PARTNER,  # Most DV cases
            'District Court': RelationshipType.INTIMATE_PARTNER,
            'Local Court': RelationshipType.INTIMATE_PARTNER,
            'Magistrates Court': RelationshipType.INTIMATE_PARTNER,
            'NSW': RelationshipType.INTIMATE_PARTNER,
            'VIC': RelationshipType.INTIMATE_PARTNER,
            'QLD': RelationshipType.INTIMATE_PARTNER
        }
        
        # Relationship context indicators
        self.context_indicators = {
            RelationshipType.INTIMATE_PARTNER: [
                'intimate partner', 'domestic violence', 'family violence',
                'de facto', 'spouse', 'partner', 'boyfriend', 'girlfriend',
                'husband', 'wife', 'marriage', 'relationship', 'former partner',
                'ex-partner', 'dating', 'cohabit'
            ],
            RelationshipType.FAMILY_PARENT_CHILD: [
                'parent', 'child', 'father', 'mother', 'son', 'daughter',
                'parental', 'custody', 'care arrangement', 'child protection'
            ],
            RelationshipType.FAMILY_ELDER_ABUSE: [
                'elder', 'aged care', 'elderly', 'senior', 'nursing home',
                'residential care', 'aged parent'
            ],
            RelationshipType.WORKPLACE_SUPERIOR: [
                'employer', 'employee', 'workplace', 'manager', 'supervisor',
                'employment', 'boss', 'work', 'colleague'
            ],
            RelationshipType.INSTITUTIONAL_CARE: [
                'care facility', 'nursing home', 'hospital', 'residential care',
                'institution', 'facility staff'
            ],
            RelationshipType.STRANGER: [
                'stranger', 'unknown person', 'assault by unknown', 'random attack'
            ]
        }
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        Process single PDF and detect harm patterns
        
        Returns comprehensive analysis including:
        - Detected patterns
        - Relationship context
        - Risk assessment
        - Escalation analysis
        - Intelligence item data
        """
        try:
            doc = fitz.open(pdf_path)
            
            # Extract text
            full_text = ""
            for page in doc:
                full_text += page.get_text()
            
            doc.close()
            
            # Extract case metadata
            metadata = self._extract_case_metadata(full_text, pdf_path)
            
            # Infer relationship context
            context = self._infer_relationship_context(full_text, metadata)
            
            # Detect harm patterns
            detected_patterns = self.db.search_text(full_text)
            
            # Calculate risk assessment
            pattern_ids = [p.id for p in detected_patterns]
            risk_assessment = self.db.calculate_risk_score(pattern_ids, context)
            
            # Find escalation paths
            escalation_analysis = self._analyze_escalation(detected_patterns)
            
            # Extract key evidence excerpts
            evidence_excerpts = self._extract_evidence_excerpts(full_text, detected_patterns)
            
            # Generate intelligence item
            intelligence_item = self._generate_intelligence_item(
                pdf_path=pdf_path,
                metadata=metadata,
                context=context,
                detected_patterns=detected_patterns,
                risk_assessment=risk_assessment,
                evidence_excerpts=evidence_excerpts
            )
            
            return {
                'success': True,
                'filename': Path(pdf_path).name,
                'case_metadata': metadata,
                'relationship_context': context.value if context else None,
                'detected_patterns': [
                    {
                        'id': p.id,
                        'name': p.name,
                        'mode': p.mode.value,
                        'mechanism': p.mechanism.value,
                        'domains': [d.value for d in p.domains],
                        'severity': p.base_severity.value,
                        'lethality_multiplier': p.lethality_multiplier,
                        'confidence': p.confidence_score
                    }
                    for p in detected_patterns
                ],
                'risk_assessment': {
                    'risk_level': risk_assessment.risk_level,
                    'base_risk_score': risk_assessment.base_risk_score,
                    'lethality_risk': risk_assessment.lethality_risk,
                    'intervention_urgency': risk_assessment.intervention_urgency,
                    'recommended_actions': risk_assessment.recommended_actions,
                    'reasoning': risk_assessment.reasoning
                },
                'escalation_analysis': escalation_analysis,
                'evidence_excerpts': evidence_excerpts[:5],  # Top 5
                'intelligence_item': intelligence_item
            }
            
        except Exception as e:
            return {
                'success': False,
                'filename': Path(pdf_path).name,
                'error': str(e)
            }
    
    def _extract_case_metadata(self, text: str, filename: str) -> Dict:
        """Extract case name, citation, court, date"""
        metadata = {
            'case_name': None,
            'citation': None,
            'court': None,
            'date': None,
            'jurisdiction': None
        }
        
        # Court detection
        for court_name in self.court_patterns.keys():
            if court_name.lower() in text.lower()[:2000]:
                metadata['court'] = court_name
                break
        
        # Citation pattern [YEAR] COURT NUMBER
        citation_pattern = r'\[(\d{4})\]\s+([A-Z]+)\s+(\d+)'
        match = re.search(citation_pattern, text[:2000])
        if match:
            metadata['citation'] = match.group(0)
            metadata['date'] = match.group(1)
        
        # Case name pattern: "X v Y" or "X v. Y"
        case_pattern = r'([A-Z][a-zA-Z\s]+)\s+v\.?\s+([A-Z][a-zA-Z\s]+)'
        match = re.search(case_pattern, text[:1000])
        if match:
            # Anonymize for SAFE
            metadata['case_name'] = f"Case Study (Australian Court {metadata.get('date', 'Unknown')})"
        
        # Jurisdiction from court name
        if 'NSW' in str(metadata['court']):
            metadata['jurisdiction'] = 'NSW'
        elif 'VIC' in str(metadata['court']) or 'Victorian' in str(metadata['court']):
            metadata['jurisdiction'] = 'VIC'
        elif 'QLD' in str(metadata['court']) or 'Queensland' in str(metadata['court']):
            metadata['jurisdiction'] = 'QLD'
        
        return metadata
    
    def _infer_relationship_context(self, text: str, metadata: Dict) -> Optional[RelationshipType]:
        """
        Infer relationship context from case text
        """
        text_lower = text.lower()
        
        # Score each context
        context_scores = {}
        
        for context_type, indicators in self.context_indicators.items():
            score = sum(1 for indicator in indicators if indicator in text_lower)
            if score > 0:
                context_scores[context_type] = score
        
        if not context_scores:
            # Default based on court if DV-related keywords present
            if any(kw in text_lower for kw in ['violence', 'abuse', 'assault', 'harm']):
                return RelationshipType.INTIMATE_PARTNER
            return None
        
        # Return context with highest score
        return max(context_scores, key=context_scores.get)
    
    def _analyze_escalation(self, detected_patterns: List[HarmPattern]) -> Dict:
        """
        Analyze escalation sequences in detected patterns
        """
        if not detected_patterns:
            return {'escalation_detected': False}
        
        # Check if patterns form escalation sequence
        pattern_ids = [p.id for p in detected_patterns]
        
        # Look for escalation paths between detected patterns
        escalation_sequences = []
        
        for pattern in detected_patterns:
            for escalation in pattern.escalates_to:
                if escalation.to_pattern_id in pattern_ids:
                    escalation_sequences.append({
                        'from': pattern.name,
                        'to': self.db.patterns[escalation.to_pattern_id].name,
                        'probability': escalation.probability,
                        'timeframe': escalation.typical_timeframe
                    })
        
        return {
            'escalation_detected': len(escalation_sequences) > 0,
            'sequences': escalation_sequences,
            'escalation_indicator_count': sum(1 for p in detected_patterns if p.escalation_indicator),
            'gateway_pattern_count': sum(1 for p in detected_patterns if p.gateway_pattern)
        }
    
    def _extract_evidence_excerpts(
        self,
        text: str,
        patterns: List[HarmPattern],
        context_chars: int = 200
    ) -> List[Dict]:
        """
        Extract text surrounding pattern keywords as evidence
        """
        excerpts = []
        text_lower = text.lower()
        
        for pattern in patterns:
            for keyword in pattern.keywords[:5]:  # Top 5 keywords per pattern
                pos = text_lower.find(keyword.lower())
                if pos != -1:
                    start = max(0, pos - context_chars)
                    end = min(len(text), pos + len(keyword) + context_chars)
                    excerpt = text[start:end].strip()
                    
                    excerpts.append({
                        'pattern': pattern.name,
                        'keyword': keyword,
                        'excerpt': excerpt,
                        'position': pos
                    })
                    
                    if len(excerpts) >= 20:  # Limit total excerpts
                        break
            
            if len(excerpts) >= 20:
                break
        
        return excerpts
    
    def _generate_intelligence_item(
        self,
        pdf_path: str,
        metadata: Dict,
        context: Optional[RelationshipType],
        detected_patterns: List[HarmPattern],
        risk_assessment: RiskAssessment,
        evidence_excerpts: List[Dict]
    ) -> Dict:
        """
        Generate SAFE intelligence item for OpenCTI import
        """
        # Generate title
        if metadata.get('case_name'):
            title = f"{metadata['case_name']}"
            if metadata.get('citation'):
                title += f" {metadata['citation']}"
        else:
            title = f"Australian Case Law: {Path(pdf_path).stem}"
        
        # Generate description
        description_parts = []
        
        # Court info
        if metadata.get('court'):
            description_parts.append(f"Court: {metadata['court']}")
        if metadata.get('jurisdiction'):
            description_parts.append(f"Jurisdiction: {metadata['jurisdiction']}")
        if metadata.get('date'):
            description_parts.append(f"Year: {metadata['date']}")
        
        # Relationship context
        if context:
            context_names = {
                RelationshipType.INTIMATE_PARTNER: "Intimate Partner Violence",
                RelationshipType.FAMILY_PARENT_CHILD: "Parent-Child Abuse",
                RelationshipType.FAMILY_ELDER_ABUSE: "Elder Abuse",
                RelationshipType.WORKPLACE_SUPERIOR: "Workplace Abuse",
                RelationshipType.INSTITUTIONAL_CARE: "Institutional Abuse",
                RelationshipType.STRANGER: "Stranger Violence"
            }
            description_parts.append(f"Context: {context_names.get(context, context.value)}")
        
        # Patterns detected
        if detected_patterns:
            pattern_names = [p.name for p in detected_patterns[:5]]
            description_parts.append(f"Patterns documented: {', '.join(pattern_names)}")
            if len(detected_patterns) > 5:
                description_parts.append(f"(+{len(detected_patterns) - 5} more patterns)")
        
        # Risk assessment
        description_parts.append(f"Risk Level: {risk_assessment.risk_level}")
        if risk_assessment.lethality_risk > 1.0:
            description_parts.append(f"Lethality Risk: {risk_assessment.lethality_risk:.1f}x baseline")
        
        # Evidence excerpt (first one)
        if evidence_excerpts:
            first_excerpt = evidence_excerpts[0]['excerpt'][:200]
            description_parts.append(f"\nKey Evidence: \"{first_excerpt}...\"")
        
        description = ". ".join(description_parts)
        
        # Intelligence item structure
        return {
            'title': title,
            'description': description,
            'source': metadata.get('court', 'Australian Court'),
            'source_type': 'Legal',
            'intelligence_stream': 'Legal',
            'survivor_voice': 'limited',  # Legal documents = limited survivor voice
            'questions': ['Q2', 'Q4', 'Q6'],  # Legal definitions, perpetrator behavior, interventions
            'published_date': f"{metadata.get('date', '2024')}-01-01T00:00:00Z",
            'country': 'Australia',
            'jurisdiction': metadata.get('jurisdiction'),
            'relationship_context': context.value if context else None,
            'harm_patterns': [
                {
                    'id': p.id,
                    'name': p.name,
                    'mode': p.mode.value,
                    'severity': p.base_severity.value
                }
                for p in detected_patterns
            ],
            'risk_assessment': {
                'level': risk_assessment.risk_level,
                'lethality_multiplier': risk_assessment.lethality_risk,
                'intervention_urgency': risk_assessment.intervention_urgency
            },
            'case_metadata': metadata,
            'file_reference': Path(pdf_path).name
        }
    
    def process_batch(self, pdf_folder: str) -> List[Dict]:
        """
        Process all PDFs in folder
        """
        pdf_folder = Path(pdf_folder)
        pdf_files = list(pdf_folder.glob('*.pdf'))
        
        print(f"Found {len(pdf_files)} PDF files")
        print("="*70)
        print()
        
        results = []
        
        for i, pdf_path in enumerate(pdf_files, 1):
            print(f"Processing {i}/{len(pdf_files)}: {pdf_path.name}")
            
            result = self.process_pdf(str(pdf_path))
            results.append(result)
            
            if result['success']:
                print(f"  ✓ Detected {len(result['detected_patterns'])} patterns")
                print(f"  Context: {result['relationship_context']}")
                print(f"  Risk: {result['risk_assessment']['risk_level']}")
                
                # Show detected patterns
                if result['detected_patterns']:
                    print(f"  Patterns:")
                    for pattern in result['detected_patterns'][:5]:
                        print(f"    - {pattern['name']} ({pattern['severity']})")
                    if len(result['detected_patterns']) > 5:
                        print(f"    ... +{len(result['detected_patterns']) - 5} more")
            else:
                print(f"  ✗ ERROR: {result['error']}")
            
            print()
        
        return results
    
    def generate_summary_report(self, results: List[Dict]) -> Dict:
        """
        Generate summary report of batch processing
        """
        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]
        
        # Aggregate pattern counts
        pattern_counts = {}
        for result in successful:
            for pattern in result['detected_patterns']:
                pattern_name = pattern['name']
                if pattern_name not in pattern_counts:
                    pattern_counts[pattern_name] = {
                        'count': 0,
                        'mode': pattern['mode'],
                        'severity': pattern['severity']
                    }
                pattern_counts[pattern_name]['count'] += 1
        
        # Sort by frequency
        top_patterns = sorted(
            pattern_counts.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )
        
        # Risk level distribution
        risk_levels = {}
        for result in successful:
            level = result['risk_assessment']['risk_level']
            risk_levels[level] = risk_levels.get(level, 0) + 1
        
        # Context distribution
        contexts = {}
        for result in successful:
            ctx = result['relationship_context']
            if ctx:
                contexts[ctx] = contexts.get(ctx, 0) + 1
        
        return {
            'total_processed': len(results),
            'successful': len(successful),
            'failed': len(failed),
            'top_patterns': top_patterns[:15],
            'risk_levels': risk_levels,
            'contexts': contexts,
            'total_patterns_detected': sum(p[1]['count'] for p in top_patterns),
            'unique_patterns': len(pattern_counts),
            'critical_risk_cases': risk_levels.get('CRITICAL', 0),
            'high_risk_cases': risk_levels.get('HIGH', 0)
        }
    
    def export_results(self, results: List[Dict], output_file: str):
        """
        Export results to JSON
        """
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"Results exported to {output_file}")
    
    def export_intelligence_items(self, results: List[Dict], output_file: str):
        """
        Export just the intelligence items for OpenCTI import
        """
        successful = [r for r in results if r['success']]
        intelligence_items = [r['intelligence_item'] for r in successful]
        
        with open(output_file, 'w') as f:
            json.dump(intelligence_items, f, indent=2, default=str)
        
        print(f"Intelligence items exported to {output_file}")
        print(f"Ready for OpenCTI import: {len(intelligence_items)} items")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    import sys

    # Initialize pattern database with ALL core patterns
    db = HarmPatternDatabase()
    db.add_patterns(all_patterns)

    print("="*70)
    print("SAFE PDF HARM PATTERN DETECTOR")
    print("="*70)
    print()
    print(f"Loaded {len(db.patterns)} harm patterns:")
    print(f"  - {sum(1 for p in db.patterns.values() if p.lethality_indicator)} with lethality indicators")
    print(f"  - {sum(1 for p in db.patterns.values() if p.escalation_indicator)} escalation indicators")
    print()
    
    # Check for PDF folder argument
    if len(sys.argv) < 2:
        print("Usage: python pdf_detector.py <pdf_folder>")
        print()
        print("Example: python pdf_detector.py /path/to/australian_cases")
        sys.exit(1)
    
    pdf_folder = sys.argv[1]
    
    # Create detector
    detector = PDFHarmPatternDetector(db)
    
    # Process batch
    results = detector.process_batch(pdf_folder)
    
    # Generate summary
    print("="*70)
    print("SUMMARY REPORT")
    print("="*70)
    print()
    
    summary = detector.generate_summary_report(results)
    
    print(f"Total PDFs processed: {summary['total_processed']}")
    print(f"Successful: {summary['successful']}")
    print(f"Failed: {summary['failed']}")
    print()
    
    print(f"Total harm patterns detected: {summary['total_patterns_detected']}")
    print(f"Unique patterns: {summary['unique_patterns']}")
    print()
    
    print("Top 10 Patterns:")
    for i, (pattern_name, data) in enumerate(summary['top_patterns'][:10], 1):
        print(f"  {i}. {pattern_name}: {data['count']} cases")
        print(f"     Mode: {data['mode']}, Severity: {data['severity']}")
    print()
    
    print("Risk Level Distribution:")
    for level, count in sorted(summary['risk_levels'].items(), reverse=True):
        print(f"  {level}: {count} cases")
    print()
    
    print("Relationship Context Distribution:")
    for context, count in sorted(summary['contexts'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {context}: {count} cases")
    print()
    
    # Export results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    results_file = f"pdf_analysis_results_{timestamp}.json"
    intel_file = f"intelligence_items_{timestamp}.json"
    
    detector.export_results(results, results_file)
    detector.export_intelligence_items(results, intel_file)
    
    print("="*70)
    print("COMPLETE")
    print("="*70)
