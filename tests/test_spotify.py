import unittest
from unittest.mock import MagicMock, patch
from services.spotify import SpotifyService, SpotifyTrack


class TestSpotifyService(unittest.TestCase):
    @patch('services.spotify.SpotifyService._login')
    def setUp(self, mock_login):
        mock_login.return_value = (MagicMock(), 'token')
        self.spotify_service = SpotifyService()
        self.spotify_service.sp = MagicMock()

    def test_get_favorites(self):
        # Mock the response from the Spotify API
        self.spotify_service.sp.current_user_saved_tracks.return_value = {
            'items': [
                {
                    'track': {
                        'name': 'Test Track 1',
                        'artists': [{'name': 'Test Artist 1'}],
                        'album': {'name': 'Test Album 1'},
                        'id': '1'
                    }
                },
                {
                    'track': {
                        'name': 'Test Track 2',
                        'artists': [{'name': 'Test Artist 2'}],
                        'album': {'name': 'Test Album 2'},
                        'id': '2'
                    }
                }
            ],
            'next': None
        }

        # Call the method to be tested
        favorites = self.spotify_service.get_favorites()

        # Assert that the correct data is returned
        self.assertEqual(len(favorites), 2)
        self.assertIsInstance(favorites[0], SpotifyTrack)
        self.assertEqual(favorites[0].name, 'Test Track 1')
        self.assertEqual(favorites[0].artists, ['Test Artist 1'])
        self.assertEqual(favorites[0].album, 'Test Album 1')
        self.assertEqual(favorites[0].id, '1')


if __name__ == '__main__':
    unittest.main()
