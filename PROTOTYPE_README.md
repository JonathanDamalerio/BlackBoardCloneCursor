# Local Static Prototype - BlackBoard Clone

This is a cleaned-up local static prototype of a BlackBoard website, converted from saved HTML pages.

## Files Structure

- **Main HTML Pages:**
  - `Activity.html` - Recent Activity page
  - `Calendar.html` - Calendar page
  - `Courses.html` - Courses page
  - `Grades.html` - Grades page
  - `Institution Page.html` - Institution/Home page
  - `Messages.html` - Messages page
  - `Profile.html` - User Profile page

- **Asset Folders:**
  Each HTML file has a corresponding `_files` folder containing:
  - CSS stylesheets
  - JavaScript files
  - Images and other assets

## Changes Made

### 1. Link Fixes
- All external URLs (http/https) have been disabled or converted to local file references
- Navigation links now point to local HTML files
- Protocol-relative URLs (//example.com) have been converted or disabled
- Base href tags have been set to "." for relative path resolution

### 2. Navigation
- AngularJS `ui-sref` navigation routes have been mapped to local HTML files
- Navigation links in the navbar now use standard `href` attributes pointing to local files
- AngularJS click handlers that cause navigation have been disabled

### 3. External Dependencies Removed/Disabled
- External analytics scripts (Pendo, Google Analytics) have been removed
- External tracking scripts have been disabled
- `window.location` redirects have been commented out
- Form submissions have been disabled to prevent navigation

### 4. Path Fixes
- CSS and image paths use relative paths to their respective `_files` folders
- All asset references are now relative and should work locally

## Usage

### Option 1: Direct File Opening
Simply open any HTML file directly in your browser:
```
file:///C:/Users/Jaydee/Downloads/BlackBoardCloneCursor/Activity.html
```

### Option 2: Local Server (Recommended)
For best results, use a simple local server:

**Python 3:**
```bash
cd "c:\Users\Jaydee\Downloads\BlackBoardCloneCursor"
python -m http.server 8000
```
Then open: http://localhost:8000/Activity.html

**Node.js (if installed):**
```bash
cd "c:\Users\Jaydee\Downloads\BlackBoardCloneCursor"
npx http-server -p 8000
```

**VS Code Live Server:**
If using VS Code, install the "Live Server" extension and right-click any HTML file → "Open with Live Server"

## Navigation

The navbar should allow navigation between pages:
- **Institution Page** → `Institution Page.html`
- **Profile** → `Profile.html`
- **Activity** → `Activity.html`
- **Calendar** → `Calendar.html`
- **Courses** → `Courses.html`
- **Grades** → `Grades.html`
- **Messages** → `Messages.html`

## Limitations

This is a **static prototype only**:
- Forms do not submit (disabled to prevent navigation)
- Dynamic content and API calls are disabled
- Some JavaScript functionality may not work
- The pages are for visual reference and navigation flow only
- No backend functionality is available

## Notes

- The pages maintain their original visual design and layout
- CSS styling is preserved
- Images and assets should load correctly
- Some AngularJS directives may still be present but navigation is handled via standard HTML links

## Troubleshooting

If links don't work:
1. Ensure you're using a local server (not file:// protocol) for best compatibility
2. Check browser console for any errors
3. Verify that all `_files` folders are present alongside their HTML files
4. Some browsers may block local file access - use a local server instead

## Scripts

- `fix_html_links.py` - Python script used to process and clean the HTML files
- `analyze_links.py` - Helper script for analyzing link patterns (can be deleted)




