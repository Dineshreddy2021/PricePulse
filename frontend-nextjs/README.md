# PricePulse Frontend (Next.js)

This is the Next.js frontend for PricePulse, a price comparison application that compares products across Meesho, Flipkart, and Amazon.

## Features

- User authentication (login/signup)
- Product search and comparison
- Dashboard with search history
- Responsive design with Tailwind CSS
- Protected routes for authenticated users

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn
- Backend API running on `http://localhost:5001`

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create a `.env.local` file (optional, defaults are set):
```env
NEXT_PUBLIC_API_URL=http://localhost:5001/api
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend-nextjs/
├── app/                    # Next.js App Router pages
│   ├── login/             # Login page
│   ├── signup/            # Signup page
│   ├── dashboard/         # User dashboard
│   ├── compare/           # Product comparison page
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── Navbar.tsx         # Navigation bar
│   ├── Footer.tsx         # Footer component
│   ├── ProductCard.tsx    # Product card component
│   ├── ProductComparison.tsx  # Product comparison component
│   └── ProtectedRoute.tsx # Route protection wrapper
├── contexts/              # React contexts
│   └── AuthContext.tsx    # Authentication context
├── lib/                   # Utilities
│   └── api.ts             # API client functions
└── package.json           # Dependencies
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## Technologies Used

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS framework
- **React Context** - State management for authentication

## API Integration

The frontend communicates with the Flask backend API. Make sure the backend is running on port 5001 (or update the API URL in `.env.local`).

## Authentication

- Users can sign up and log in
- JWT tokens are stored in localStorage
- Protected routes require authentication
- Automatic redirect to login if not authenticated

## Notes

- The frontend uses the App Router (Next.js 13+)
- All pages are client components for interactivity
- API calls are made from client-side components
- Tailwind CSS is configured and ready to use

