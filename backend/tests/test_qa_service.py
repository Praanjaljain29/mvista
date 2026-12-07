import pytest
from unittest.mock import MagicMock, patch

def test_abstain_when_no_evidence():
    from app.services.qa_service import VideoQAService
    from app.providers.base import ProviderStatus
    
    retrieval = MagicMock()
    retrieval.get_status.return_value = ProviderStatus.CONFIGURED
    retrieval.retrieve.return_value = []
    
    db = MagicMock()
    db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = []
    
    with patch('app.providers.registry.registry') as mock_registry:
        mock_registry.get.side_effect = lambda name: retrieval if name == 'retrieval' else None
        service = VideoQAService()
        result = service.answer(db=db, conversation_id=1, video_id=1, question="what?")
        assert result.abstained is True

def test_retrieve_uses_video_id():
    from app.services.qa_service import VideoQAService
    from app.providers.base import ProviderStatus
    
    retrieval = MagicMock()
    retrieval.get_status.return_value = ProviderStatus.CONFIGURED
    retrieval.retrieve.return_value = []
    
    db = MagicMock()
    db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = []
    
    with patch('app.providers.registry.registry') as mock_registry:
        mock_registry.get.side_effect = lambda name: retrieval if name == 'retrieval' else None
        service = VideoQAService()
        service.answer(db=db, conversation_id=1, video_id=42, question="test?")
        call = retrieval.retrieve.call_args
        context = call[0][1] if len(call[0]) > 1 else call[1].get('context', {})
        assert context.get('video_id') == 42
