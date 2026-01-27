import re
import sys
import requests
import feedparser
import urllib.request
from time import strptime


# All YouTube channels and playlists have a rss feed.
# This library tries to replicate the functionality from feedparser, but before
#   making some changes to the url of the youtube channel/playlist and then
#   converting the entries to a podcast-like feed.


# This are the url that youtube exposes to read a channel or playlist as a rss feed
CHANNEL_FEED_PREFFIX = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
PLAYLIST_FEED_PREFFIX = "https://www.youtube.com/feeds/videos.xml?playlist_id={playlist_id}"


def get_feed_by_channel(channel_id: str) -> str:
    return str(CHANNEL_FEED_PREFFIX).replace("{channel_id}", channel_id)


def get_feed_by_playlist(playlist_id: str) -> str:
    return str(PLAYLIST_FEED_PREFFIX).replace("{playlist_id}", playlist_id)


# Convert a youtube-rss-feed to a podcast-rss-feed. Some properties are the
#   same, others needs to be created from others already in the xml.
def parse(url: str) -> dict:
    # If a pure youtube url was provided, convert to a feed url
    yt_feed_url = get_feed_url_from_yt_url(url)

    original_feed = feedparser.parse(yt_feed_url)

    # The main podfox script needs these properties
    #   feed -> tittle (already)
    #   entry -> published (already, but needs to convert)
    #            links -> type (missing)
    #                     href (already)
    #            title (already)
    # Adapt the entries for correct parsing
    for entry in original_feed.entries:
        if hasattr(entry, 'links'):
            for link in entry.links:
                link["type"] = "audio/mp3"
        if hasattr(entry, 'published'):
            entry["published"] = strptime(entry.published, '%Y-%m-%dT%H:%M:%S%z')

    return original_feed


def get_feed_url_from_yt_url(url: str) -> str:
    # Search for a playlist_id
    playlist_id = re.search(r"[\&\$]list\=(\w+)?", url)
    if (playlist_id):
        print("Converted Youtube URL to playlist feed: ", get_feed_by_playlist(playlist_id.group(1)))
        return get_feed_by_playlist(playlist_id.group(1))

    # Search for a channel id
    # Some channels are repesented whit his @ instead of a channel_id, so grab it from the html
    # Create a request with headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    req = urllib.request.Request(url, headers=headers)
    contents = urllib.request.urlopen(req).read().decode('utf-8')
    rss_url = re.findall(r'https://www\.youtube\.com/feeds/videos\.xml.*?(?=")', contents)
    if (len(rss_url)):
        print("Converted Youtube URL to channel feed: ", rss_url[0])
        return rss_url[0]

    # For last, not discard the change the url is already a feed url
    return url


def is_a_yt_resource(url: str) -> bool:
    return "youtube.com" in url

