from time import sleep
from typing import List

from equivalence_manager import EquivalenceManager
from services.music_service_interface import MusicServiceSyncInterface, TrackItemInterface
from persistance import load_from_pickle, dump_to_pickle
from services.spotify import SpotifyService
from services.tidal import TidalService


class ImporterClass:
    _favourites_file_name = "favorites"

    def __init__(self, from_service: MusicServiceSyncInterface, to_service: MusicServiceSyncInterface):
        self.from_service = from_service
        self.to_service = to_service
        self.origin_favorites = []
        self.target_favorites = []
        self.equivalence_manager = self._load_manager()

    def _load_favorites_from_service_file(self, service: MusicServiceSyncInterface):
        """Loads favorites from a pickle file."""
        favs = load_from_pickle(self._favourites_file_name, service.get_user_path_service())
        return favs

    def _dump_favorites(self, service: MusicServiceSyncInterface, favorites):
        """Dumps favorites to a pickle file."""
        dump_to_pickle(self._favourites_file_name, favorites, path=service.get_user_path_service())

    def _load_favorites_for_service(self, service: MusicServiceSyncInterface, using_cache):
        """Loads favorites for a service, using cache if available."""
        favorites = None
        if using_cache:
            favorites = self._load_favorites_from_service_file(service)
        if not favorites:
            favorites = service.get_favorites()
        if using_cache:
            self._dump_favorites(service, favorites)
        return favorites

    def load_favorites(self, using_cache=True):
        """Loads favorites for both the source and destination services."""
        self.origin_favorites = self._load_favorites_for_service(self.from_service, using_cache)
        self.target_favorites = self._load_favorites_for_service(self.to_service, using_cache)

    def _dump_manager(self):
        """Dumps the equivalence manager to a pickle file."""
        dump_to_pickle("manager", self.equivalence_manager)

    def _load_manager(self):
        """Loads the equivalence manager from a pickle file."""
        manager = load_from_pickle("manager")
        if manager is None:
            manager = EquivalenceManager()
        return manager

    def compare_favorites(self):
        """
        Compares the favorites between the two services and identifies any discrepancies.
        """
        origin_favorites_by_id = {x.id: x for x in self.origin_favorites}
        target_favorites_by_id = {x.id: x for x in self.target_favorites}

        for track_origin in self.origin_favorites:
            target_track = self.equivalence_manager.get_track_from_origin(track_origin)
            if not target_track:
                # print("not have eq", track_origin)
                pass
            else:
                if not target_track.name == track_origin.name and target_track.artists[0] == track_origin.artists[0]:
                    print("posible missMatch ?", track_origin, target_track)
                else:
                    if target_track.id not in target_favorites_by_id:
                        print("this song is not in target favorites", target_track)

    def sync_favorites(self):
        """
        Synchronizes the favorites from the source service to the destination service.
        """
        self.load_favorites()
        self.compare_favorites()

        # Get the tracks that are in the source service but not the destination service
        tracks_to_add = []
        for track in self.origin_favorites:
            if not self.equivalence_manager.get_track_from_origin(track):
                tracks_to_add.append(track)

        if not tracks_to_add:
            print("No new tracks to add.")
            return

        # Get the equivalents for the new tracks
        target_equivalents, errors, equivalent_dict = self._get_equivalents(tracks_to_add)

        if not target_equivalents:
            print("No equivalents found for the new tracks.")
            return

        # Add the new tracks to the destination service
        step = 50
        i = 0
        ids = list(equivalent_dict.values())
        while i < len(target_equivalents):
            print(f"Adding {i} to {i+step} of {len(target_equivalents)} tracks")
            self.to_service.add_favorites(ids[i:step + i])
            i += step
            sleep(30)

    def _get_equivalents(self, items: List[TrackItemInterface]):
        """
        Gets the equivalent tracks in the destination service for a list of tracks from the source service.
        """
        founded = []
        error = []
        orgin_target_dict = {}
        for track in items:
            target_track = self.equivalence_manager.get_track_from_origin(track)
            if target_track is None:
                target_track = self.to_service.search_for_track_id(query=track.name, artist=track.artists[0],
                                                                   album=track.album)
                if target_track:
                    self.equivalence_manager.add_track_equivalence(track, target_track)

            if target_track is not None:
                founded.append(target_track)
                orgin_target_dict[track.id] = target_track.id
            else:
                error.append(track)
        return founded, error, orgin_target_dict


if __name__ == '__main__':
    spotify = SpotifyService()
    tidal = TidalService()
    instance = ImporterClass(tidal, spotify)
    instance.sync_favorites()
