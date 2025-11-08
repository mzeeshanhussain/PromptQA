# PromptQA Frontend - Quick Start Guide

## Prerequisites
- Node.js 18+ installed
- npm or yarn package manager
- Backend API running (or configured API URL)

## Installation

### 1. Navigate to frontend directory
```bash
cd /Users/zeeshan_1/Documents/PromptQA/frontend
```

### 2. Install dependencies
```bash
npm install
```

### 3. Create environment file
```bash
# Create .env file in frontend root
echo "VITE_API_URL=http://localhost:8000" > .env
```

### 4. Start development server
```bash
npm run dev
```

The application will open at `http://localhost:5173`

## Project Commands

```bash
# Development
npm run dev          # Start dev server with hot reload

# Production
npm run build        # Build for production
npm run preview      # Preview production build

# Code Quality
npm run lint         # Run ESLint
npm run format       # Format code (if configured)
```

## Environment Variables

Create a `.env` file in the frontend directory:

```env
# Required
VITE_API_URL=http://localhost:8000

# Optional
VITE_APP_NAME=PromptQA
VITE_APP_VERSION=1.0.0
```

## First Test Run

1. **Start the application**
   ```bash
   npm run dev
   ```

2. **Open browser** to `http://localhost:5173`

3. **Create a test**:
   - Navigate to Home page (/)
   - Select "Single Prompt" test type
   - Choose a provider (e.g., OpenAI)
   - Select a model (e.g., gpt-3.5-turbo)
   - Enter your API key
   - Write a prompt
   - Configure evaluation (optional)
   - Click "Run Test"

4. **View results**:
   - Wait for test completion
   - Click "View Results"
   - Analyze responses and scores

## File Structure

```
frontend/
├── src/
│   ├── components/      # React components
│   ├── hooks/          # Custom React hooks
│   ├── pages/          # Page components
│   ├── services/       # API services
│   ├── utils/          # Utility functions
│   ├── App.jsx         # Main app
│   ├── main.jsx        # Entry point
│   └── index.css       # Global styles
├── public/             # Static assets
├── .env                # Environment variables
├── package.json        # Dependencies
├── vite.config.js      # Vite configuration
└── tailwind.config.js  # Tailwind CSS config
```

## API Configuration

The frontend expects the following API endpoints:

```
GET    /providers                 # List providers
GET    /providers/{provider}/models  # List models
POST   /test/run                 # Run test
GET    /test/status/{job_id}     # Get test status
GET    /results                  # List results
GET    /results/{id}             # Get result details
POST   /test-cases               # Create test case
GET    /test-cases               # List test cases
```

## Troubleshooting

### Port Already in Use
```bash
# Change port in vite.config.js
export default defineConfig({
  server: {
    port: 3000  // Change to desired port
  }
})
```

### API Connection Issues
1. Check backend is running
2. Verify VITE_API_URL in .env
3. Check CORS configuration on backend
4. Open browser console for errors

### Dependencies Issues
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Build Issues
```bash
# Clear Vite cache
rm -rf .vite
npm run build
```

## Common Tasks

### Add New Provider
1. Update `PROVIDERS` in `src/utils/constants.js`
2. Add provider label to `PROVIDER_LABELS`
3. Backend must support the provider

### Customize Theme
1. Edit `tailwind.config.js` for colors
2. Update `src/index.css` for global styles
3. Modify component styles as needed

### Add New Page
1. Create component in `src/pages/`
2. Add route in `src/App.jsx`
3. Add navigation link in `src/components/layout/Header.jsx`

## Development Tips

### Component Development
- Use existing components from `src/components/common/`
- Follow naming conventions (PascalCase for components)
- Add JSDoc comments for props
- Keep components small and focused

### State Management
- Use custom hooks for complex logic
- Keep UI state in components
- Use callbacks for child-to-parent communication

### Styling
- Use Tailwind CSS utility classes
- Follow existing color scheme
- Maintain responsive design
- Use custom CSS classes sparingly

### API Calls
- Always use functions from `src/services/api.js`
- Handle errors with try-catch
- Show loading states
- Display user-friendly messages

## Performance Tips

1. **Lazy Load Routes** (optional):
```javascript
const Home = lazy(() => import('./pages/Home'));
```

2. **Memoize Expensive Components**:
```javascript
const MemoizedComponent = React.memo(Component);
```

3. **Debounce Search Inputs** (already implemented in helpers)

4. **Use Production Build** for testing performance

## Security Best Practices

1. **Never commit API keys** to version control
2. **Use environment variables** for configuration
3. **Validate user input** before API calls
4. **Sanitize data** before displaying
5. **Use HTTPS** in production

## Deployment

### Build for Production
```bash
npm run build
```

Output will be in `dist/` directory.

### Deploy to Vercel
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

### Deploy to Netlify
```bash
# Install Netlify CLI
npm i -g netlify-cli

# Deploy
netlify deploy --prod
```

### Environment Variables in Production
Set these in your hosting platform:
- `VITE_API_URL` - Your production API URL

## Support

For issues or questions:
1. Check browser console for errors
2. Verify API is accessible
3. Check network tab in DevTools
4. Review implementation docs

## Next Steps

1. ✅ **Customize** branding and colors
2. ✅ **Test** all features with your backend
3. ✅ **Deploy** to production
4. ⭐ **Add** authentication if needed
5. ⭐ **Implement** dark mode
6. ⭐ **Add** unit tests

---

**Ready to go!** Start the dev server and begin testing your LLMs.
