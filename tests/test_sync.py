import unittest
from unittest.mock import MagicMock, patch
from sync import ImporterClass
from services.spotify import SpotifyTrack
from services.tidal import TidalTrack
from equivalence_manager import EquivalenceManager


class TestImporterClass(unittest.TestCase):
    @patch('sync.EquivalenceManager')
    def setUp(self, mock_equivalence_manager):
        self.mock_from_service = MagicMock()
        self.mock_to_service = MagicMock()
        self.importer = ImporterClass(self.mock_from_service, self.mock_to_service)
        self.importer.equivalence_manager = mock_equivalence_manager

    def test_sync_favorites(self):
        # Mock the favorites from the source service
        track1 = SpotifyTrack(name='Test Track 1', artists=['Test Artist 1'], album='Test Album 1', id='1')
        track2 = SpotifyTrack(name='Test Track 2', artists=['Test Artist 2'], album='Test Album 2', id='2')
        self.mock_from_service.get_favorites.return_value = [
            track1,
            track2
        ]

        # Mock the favorites from the destination service
        self.mock_to_service.get_favorites.return_value = [
            TidalTrack(name='Test Track 1', artists=['Test Artist 1'], album='Test Album 1', id='1')
        ]

        # Mock the equivalence manager
        def get_track_from_origin_side_effect(track):
            if track.id == '1':
                return TidalTrack(name='Test Track 1', artists=['Test Artist 1'], album='Test Album 1', id='1')
            return None
        self.importer.equivalence_manager.get_track_from_origin.side_effect = get_track_from_origin_side_effect

        # Mock the search_for_track_id method
        self.mock_to_service.search_for_track_id.return_value = TidalTrack(
            name='Test Track 2', artists=['Test Artist 2'], album='Test Album 2', id='2'
        )

        # Call the method to be tested
        self.importer.sync_favorites()

        # Assert that the correct methods are called
        self.mock_to_service.add_favorites.assert_called_once_with(['2'])


if __name__ == '__main__':
    unittest.main()
