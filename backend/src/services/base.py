from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from models.resume import Resume, TailorResponse

class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    
    All LLM providers (Gemini, Groq, Sarvam, HuggingFace, etc.) must inherit
    from this class and implement all abstract methods.
    
    Attempting to instantiate a subclass without implementing all abstract
    methods will raise TypeError at instantiation time.
    
    Additionally, the method stubs raise NotImplementedError as a safety net
    for any edge case where ABC enforcement is bypassed.
    """

    @abstractmethod
    def tailor_resume(
        self, resume: Resume, job_description: str
    ) -> Optional[TailorResponse]:
        """
        Tailor a resume to match a job description.

        Args:
            resume: The original resume to be tailored
            job_description: The target job description text

        Returns:
            A TailorResponse with the enhanced resume, or None if the 
            provider failed to generate a response.
            
        Raises:
            NotImplementedError: If the subclass does not implement this method.
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement tailor_resume()"
        )

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """
        Return the human-readable name of this LLM provider.
        
        Returns:
            A string identifier for the provider (e.g., "Gemini", "Groq", "Sarvam")
            
        Raises:
            NotImplementedError: If the subclass does not implement this property.
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement provider_name property"
        )
