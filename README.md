# Sharefood AI API

A TikTok-style social platform for food sharing, built with FastAPI.

## Features

### User Authentication
- Email/password signup and login (JWT-based)
- Social login: Google, Apple, Facebook

### User Profile
- Create, update, and delete profile (bio, profile picture)
- View any user's profile
- Search users by username or email
- List all users

### Media Upload & Feed
- Upload food pictures or videos with description, hashtags, and location
- View your own uploads and others'
- Feed:
  - **Following Feed**: See posts from users you follow
  - **Trending Feed**: See trending posts (by views/reactions)
- Search media by description, hashtags, media type, or location

### Social Features
- **Views**: Register and count views on media
- **Reactions**: Like, Love, Yummy, etc. (add/remove, list)
- **Comments**: Threaded comments (replies supported)
- **Shares**: Register and count shares
- **Favorites**: Save media to your favorites, list/remove favorites
- **Follow**: Follow/unfollow users, see followers/following lists

### Activity & Notifications
- Activity feed: See your recent uploads, reactions, comments, follows
- Notifications:
  - Likes, comments, replies, follows, shares
  - New chat messages
  - All notifications available via `/user/{user_id}/notifications`

### Chat (Direct Messaging)
- 1-on-1 chat rooms (start chat, list rooms)
- Send and receive messages (REST and WebSocket real-time)
- Unread message counts per room
- Notifications for new messages

### Security
- All sensitive endpoints require JWT authentication
- Only owners can edit/delete their own content

### API Documentation
- Interactive Swagger UI at `/docs`

## Setup

1. **Clone the repo**
2. **Install dependencies**:
   ```sh
   pip install -r requirements.txt
   ```
3. **Set up your `.env` file** (see example in codebase)
4. **Run database migrations** (or use provided scripts)
5. **Start the server**:
   ```sh
   uvicorn app.main:app --reload
   ```
6. **Visit** [http://localhost:8000/docs](http://localhost:8000/docs) for API docs

## Social Login Setup
- **Google**: Configure OAuth and use the Google ID token from the frontend
- **Apple**: Configure Apple Sign-In and use the identity token
- **Facebook**: Set your Facebook App ID and Secret in the backend

## WebSocket Chat Example
- Connect to: `ws://localhost:8000/api/v1/chat/ws/chat/{room_id}`
- Send/receive JSON messages: `{ "sender_id": <your_user_id>, "content": "Hello!" }`

## Contributing
Pull requests welcome!

## License
MIT 