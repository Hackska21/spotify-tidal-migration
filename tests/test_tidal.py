import unittest
from unittest.mock import MagicMock, patch
from services.tidal import TidalService, TidalTrack


class TestTidalService(unittest.TestCase):
    def setUp(self):
        self.mock_tidal_session = MagicMock()
        self.tidal_service = TidalService()
        self.tidal_service._session = self.mock_tidal_session

    def test_get_favorites(self):
        # Mock the response from the Tidal API
        track1 = MagicMock()
        track1.name = 'Test Track 1'
        artist1 = MagicMock()
        artist1.name = 'Test Artist 1'
        track1.artists = [artist1]
        track1.album.name = 'Test Album 1'
        track1.id = '1'

        track2 = MagicMock()
        track2.name = 'Test Track 2'
        artist2 = MagicMock()
        artist2.name = 'Test Artist 2'
        track2.artists = [artist2]
        track2.album.name = 'Test Album 2'
        track2.id = '2'

        self.mock_tidal_session.user.favorites.tracks.return_value = [
            track1,
            track2
        ]

        # Call the method to be tested
        favorites = self.tidal_service.get_favorites()

        # Assert that the correct data is returned
        self.assertEqual(len(favorites), 2)
        self.assertIsInstance(favorites[0], TidalTrack)
        self.assertEqual(favorites[0].name, 'Test Track 1')
        self.assertEqual(favorites[0].artists, ['Test Artist 1'])
        self.assertEqual(favorites[0].album, 'Test Album 1')
        self.assertEqual(favorites[0].id, '1')


if __name__ == '__main__':
    unittest.main()
