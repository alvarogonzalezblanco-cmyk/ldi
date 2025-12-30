from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy import Date 
from app.database import Base



class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    
    filename = Column(String, nullable=True)
    file_path = Column(String, nullable=True)
    source = Column(String)  # "text" | "pdf"
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    
    action_type = Column(String)
    deadline_type = Column(String)
    deadline_value = Column(String, nullable=True)
    due_date = Column(Date, nullable=True)
    pdf_page = Column(Integer, nullable=True)

    llm_risk = Column(String)
    rule_risk = Column(String)
    final_risk = Column(String)

    requires_human_validation = Column(Boolean, default=True)
    validated = Column(Boolean, default=False)
    
    notified = Column(Boolean, default=False)
    
    raw_data = Column(JSON)

    created_at = Column(DateTime(timezone=True), server_default=func.now())