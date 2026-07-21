import pytest
from django.test import TestCase
from apps.aid.models import AidRequest, AidCommitment
from apps.aid.utils import did_to_hex_pubkey, generate_coordination_room_jid


class TestZeroCustodyAndNostrSchema(TestCase):
    """Verify zero-custody compliance and Nostr serialization."""
    
    def test_no_financial_fields(self):
        """Assert models have no financial/fiat/escrow fields."""
        aid_request_fields = [f.name for f in AidRequest._meta.get_fields()]
        aid_commitment_fields = [f.name for f in AidCommitment._meta.get_fields()]
        
        financial_keywords = ['payment', 'currency', 'credit', 'transaction', 'price', 'cost', 'fee', 'escrow', 'fiat', 'crypto', 'wallet', 'balance']
        
        for field in aid_request_fields + aid_commitment_fields:
            self.assertFalse(
                any(keyword in field.lower() for keyword in financial_keywords),
                f"Financial field detected: {field}"
            )
    
    def test_nostr_payload_structure(self):
        """Verify Nostr event structure matches Kind 30024 specification."""
        request = AidRequest.objects.create(
            title="Test Request",
            creator_did="did:test:123",
            context_type=AidRequest.ContextType.LABOR,
            description="Test description",
            geohash_anchor="9q8yy",
            geographic_scope="dkc.il.us",
            status=AidRequest.Status.OPEN
        )
        
        payload = request.to_nostr_payload()
        
        # Verify required keys
        self.assertEqual(payload["kind"], 30024)
        self.assertIn("tags", payload)
        self.assertIn("content", payload)
        self.assertIn("created_at", payload)
        
        # Verify tags contain required elements
        tags = payload["tags"]
        tag_dict = {tag[0]: tag[1] for tag in tags}
        
        self.assertIn("d", tag_dict)  # d-identifier
        self.assertIn("title", tag_dict)
        self.assertIn("context_type", tag_dict)
        self.assertIn("geohash", tag_dict)
        self.assertIn("geographic_scope", tag_dict)
        self.assertIn("status", tag_dict)
        self.assertIn("creator_did", tag_dict)
        self.assertIn("created_at", tag_dict)


class TestXMPPUtilities(TestCase):
    """Test XMPP utility functions."""
    
    def test_did_to_hex_pubkey(self):
        """Test DID conversion to alphanumeric hex string."""
        test_cases = [
            ("did:key:z6MknA51SL2ZvxvZ1aNz7S5vq3p1Y2uN1vZvZ1aNz7S5", "6d6b6e4151534c325a7678765a31614e7a37533576713370315932754e31765a765a31614e7a375335"),
            ("did:example:123456789", "123456789"),
            ("did:web:example.com", "examplecom"),
            ("z6MkqRYqQiSgvZQdnBytw86Qbs2ZWUkGv22od935YF4s8M7V", "6dB86b222d935F487"),
        ]
        
        for did_input, expected_hex in test_cases:
            result = did_to_hex_pubkey(did_input)
            # Verify result is alphanumeric and contains no illegal characters
            self.assertTrue(result.isalnum(), f"Result contains non-alphanumeric chars: {result}")
            self.assertFalse(':' in result, "Result contains colons")
            self.assertGreaterEqual(len(result), 8, "Result too short for XMPP nodeprep")
            self.assertLessEqual(len(result), 32, "Result too long")
    
    def test_generate_coordination_room_jid(self):
        """Test room JID generation."""
        room_jid = generate_coordination_room_jid()
        
        # Verify format
        self.assertTrue(room_jid.startswith("help_"))
        self.assertTrue(room_jid.endswith("@conference.iyou.me"))
        
        # Verify UUID part is 12 characters
        uuid_part = room_jid.split("_")[1].split("@")[0]
        self.assertEqual(len(uuid_part), 12)
        self.assertTrue(uuid_part.isalnum())


class TestGeographicFiltering(TestCase):
    """Test geographic scope filtering."""
    
    def setUp(self):
        """Create test data with different geographic scopes."""
        self.dkc_request = AidRequest.objects.create(
            title="DeKalb Request",
            creator_did="did:test:dkc",
            context_type=AidRequest.ContextType.LABOR,
            description="DeKalb County request",
            geohash_anchor="9q8yy",
            geographic_scope="dkc.il.us",
            status=AidRequest.Status.OPEN
        )
        
        self.cook_request = AidRequest.objects.create(
            title="Cook Request",
            creator_did="did:test:cook",
            context_type=AidRequest.ContextType.EQUIPMENT,
            description="Cook County request",
            geohash_anchor="9q8zz",
            geographic_scope="cook.il.us",
            status=AidRequest.Status.OPEN
        )
        
        self.global_request = AidRequest.objects.create(
            title="Global Request",
            creator_did="did:test:global",
            context_type=AidRequest.ContextType.COORDINATION,
            description="Global request",
            geohash_anchor="",
            geographic_scope="global",
            status=AidRequest.Status.OPEN
        )
    
    def test_dashboard_view_filtering(self):
        """Test AidDashboardView geographic filtering."""
        from apps.aid.views import AidDashboardView
        
        # Test DeKalb County filtering
        class MockDeKalbRequest:
            geographic_scope = "dkc.il.us"
        
        view = AidDashboardView()
        view.request = MockDeKalbRequest()
        dkc_queryset = view.get_queryset()
        
        self.assertEqual(dkc_queryset.count(), 1)
        self.assertEqual(dkc_queryset.first().id, self.dkc_request.id)
        
        # Test Cook County filtering
        class MockCookRequest:
            geographic_scope = "cook.il.us"
        
        view.request = MockCookRequest()
        cook_queryset = view.get_queryset()
        
        self.assertEqual(cook_queryset.count(), 1)
        self.assertEqual(cook_queryset.first().id, self.cook_request.id)
        
        # Test global scope
        class MockGlobalRequest:
            geographic_scope = "global"
        
        view.request = MockGlobalRequest()
        global_queryset = view.get_queryset()
        
        self.assertEqual(global_queryset.count(), 3)  # All requests
