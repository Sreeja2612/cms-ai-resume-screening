"""
Document Processing Pipeline - Handles extraction from various document types
"""
import logging
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class DocumentType(Enum):
    """Document types in screening process"""
    POSITION_DESCRIPTION = "position_description"
    RESUME = "resume"
    SF50 = "sf50"
    DD214 = "dd214"
    SF15 = "sf15"
    QUESTIONNAIRE = "questionnaire"


@dataclass
class Document:
    """Represents a processed document"""
    document_type: DocumentType
    content: str
    source_path: Optional[str] = None
    extracted_data: Optional[Dict] = None
    extraction_confidence: float = 0.0
    errors: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class DocumentProcessor:
    """Processes various document types and extracts structured data"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
    
    def load_document(self, file_path: str, doc_type: DocumentType) -> Document:
        """Load document from file"""
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"Document not found: {file_path}")
            
            # Read content
            if path.suffix.lower() == '.pdf':
                content = self._extract_pdf_text(file_path)
            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            
            return Document(
                document_type=doc_type,
                content=content,
                source_path=str(file_path)
            )
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {str(e)}")
            doc = Document(
                document_type=doc_type,
                content="",
                source_path=str(file_path)
            )
            doc.errors.append(f"Failed to load: {str(e)}")
            return doc
    
    def process_position_description(self, doc: Document) -> Document:
        """Extract requirements from position description/JOA"""
        if self.llm_client is None:
            doc.errors.append("LLM client not configured")
            return doc
        
        try:
            response = self.llm_client.extract_position_requirements(doc.content)
            if response.error:
                doc.errors.append(response.error)
                return doc
            
            doc.extracted_data = response.parsed_data
            doc.extraction_confidence = response.confidence
            return doc
        except Exception as e:
            logger.error(f"Error processing position description: {str(e)}")
            doc.errors.append(str(e))
            return doc
    
    def process_resume(self, doc: Document) -> Document:
        """Extract structured data from resume"""
        if self.llm_client is None:
            doc.errors.append("LLM client not configured")
            return doc
        
        try:
            response = self.llm_client.extract_resume_content(doc.content)
            if response.error:
                doc.errors.append(response.error)
                return doc
            
            doc.extracted_data = response.parsed_data
            doc.extraction_confidence = response.confidence
            return doc
        except Exception as e:
            logger.error(f"Error processing resume: {str(e)}")
            doc.errors.append(str(e))
            return doc
    
    def process_sf50(self, doc: Document) -> Document:
        """Extract data from SF-50 form"""
        if self.llm_client is None:
            doc.errors.append("LLM client not configured")
            return doc
        
        try:
            response = self.llm_client.extract_sf50_content(doc.content)
            if response.error:
                doc.errors.append(response.error)
                return doc
            
            doc.extracted_data = response.parsed_data
            doc.extraction_confidence = response.confidence
            return doc
        except Exception as e:
            logger.error(f"Error processing SF-50: {str(e)}")
            doc.errors.append(str(e))
            return doc
    
    def process_dd214(self, doc: Document) -> Document:
        """Extract military service data from DD-214"""
        if self.llm_client is None:
            doc.errors.append("LLM client not configured")
            return doc
        
        try:
            response = self.llm_client.extract_dd214_content(doc.content)
            if response.error:
                doc.errors.append(response.error)
                return doc
            
            doc.extracted_data = response.parsed_data
            doc.extraction_confidence = response.confidence
            return doc
        except Exception as e:
            logger.error(f"Error processing DD-214: {str(e)}")
            doc.errors.append(str(e))
            return doc
    
    def process_document(self, doc: Document) -> Document:
        """Route document to appropriate processor"""
        if doc.document_type == DocumentType.POSITION_DESCRIPTION:
            return self.process_position_description(doc)
        elif doc.document_type == DocumentType.RESUME:
            return self.process_resume(doc)
        elif doc.document_type == DocumentType.SF50:
            return self.process_sf50(doc)
        elif doc.document_type == DocumentType.DD214:
            return self.process_dd214(doc)
        else:
            doc.errors.append(f"Unknown document type: {doc.document_type}")
            return doc
    
    def _extract_pdf_text(self, pdf_path: str) -> str:
        """Extract text from PDF (basic implementation)"""
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
            return text
        except ImportError:
            logger.warning("PyPDF2 not installed; returning empty PDF content")
            return ""
        except Exception as e:
            logger.warning(f"Error extracting PDF text: {str(e)}")
            return ""


class ApplicantProfile:
    """Represents a complete applicant profile with all documents"""
    
    def __init__(self, applicant_id: str, name: str = ""):
        self.applicant_id = applicant_id
        self.name = name
        self.documents: Dict[DocumentType, Document] = {}
        self.resume_data: Optional[Dict] = None
        self.sf50_data: Optional[Dict] = None
        self.dd214_data: Optional[Dict] = None
        self.questionnaire_responses: Dict[str, str] = {}
        self.processing_errors: List[str] = []
    
    def add_document(self, doc: Document):
        """Add processed document to profile"""
        self.documents[doc.document_type] = doc
        
        # Update specific data structures
        if doc.extracted_data:
            if doc.document_type == DocumentType.RESUME:
                self.resume_data = doc.extracted_data
                if not self.name and "candidate_name" in doc.extracted_data:
                    self.name = doc.extracted_data["candidate_name"]
            elif doc.document_type == DocumentType.SF50:
                self.sf50_data = doc.extracted_data
            elif doc.document_type == DocumentType.DD214:
                self.dd214_data = doc.extracted_data
        
        # Track errors
        if doc.errors:
            self.processing_errors.extend(doc.errors)
    
    def has_required_documents(self) -> Tuple[bool, List[str]]:
        """Check if applicant has all required documents"""
        # For assessment, only a resume is strictly required. SF-50 and DD-214
        # are optional supporting documents; missing ones will be noted but
        # should not block qualification assessment.
        required = [DocumentType.RESUME]
        missing = [doc_type for doc_type in required if doc_type not in self.documents]
        return len(missing) == 0, [doc.value for doc in missing]
    
    def to_dict(self) -> Dict:
        """Convert profile to dictionary"""
        return {
            "applicant_id": self.applicant_id,
            "name": self.name,
            "resume_data": self.resume_data,
            "sf50_data": self.sf50_data,
            "dd214_data": self.dd214_data,
            "questionnaire_responses": self.questionnaire_responses,
            "processing_errors": self.processing_errors,
            "document_count": len(self.documents)
        }


class PositionProfile:
    """Represents a position with extracted requirements"""
    
    def __init__(self, position_id: str, title: str = ""):
        self.position_id = position_id
        self.title = title
        self.requirements_document: Optional[Document] = None
        self.competencies: List[Dict] = []
        self.keywords: List[str] = []
        self.minimum_qualifications: Dict = {}
        self.required_documents: List[str] = []
        self.processing_errors: List[str] = []
    
    def add_requirements_document(self, doc: Document):
        """Add and process position requirements document"""
        self.requirements_document = doc
        
        if doc.extracted_data:
            self.competencies = doc.extracted_data.get("competencies", [])
            self.keywords = doc.extracted_data.get("keywords", [])
            self.minimum_qualifications = doc.extracted_data.get("minimum_qualifications", {})
            self.required_documents = doc.extracted_data.get("required_documents", [])
            if not self.title and "position_title" in doc.extracted_data:
                self.title = doc.extracted_data["position_title"]
        
        if doc.errors:
            self.processing_errors.extend(doc.errors)
    
    def to_dict(self) -> Dict:
        """Convert position to dictionary"""
        return {
            "position_id": self.position_id,
            "title": self.title,
            "competencies": self.competencies,
            "keywords": self.keywords,
            "minimum_qualifications": self.minimum_qualifications,
            "required_documents": self.required_documents,
            "processing_errors": self.processing_errors
        }


def create_document_processor(llm_client=None) -> DocumentProcessor:
    """Factory function to create document processor"""
    return DocumentProcessor(llm_client=llm_client)
