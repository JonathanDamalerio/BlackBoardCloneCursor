#!/usr/bin/env python3
"""
Script to convert saved website HTML files into a clean local static prototype.
Fixes links, removes external dependencies, and ensures local navigation works.
"""

import re
import os
from pathlib import Path
from urllib.parse import urlparse, unquote

# Main HTML files to process
MAIN_HTML_FILES = [
    "Activity.html",
    "Calendar.html",
    "Courses.html",
    "Grades.html",
    "Institution Page.html",
    "Messages.html",
    "Profile.html"
]

# Map of common page names/URLs to local HTML files
PAGE_MAPPING = {
    "activity": "Activity.html",
    "calendar": "Calendar.html",
    "courses": "Courses.html",
    "grades": "Grades.html",
    "institution": "Institution Page.html",
    "messages": "Messages.html",
    "profile": "Profile.html",
}

def normalize_page_name(url_path):
    """Extract page name from URL path and map to local file."""
    url_path = url_path.lower().strip('/')
    for key, filename in PAGE_MAPPING.items():
        if key in url_path:
            return filename
    return None

def fix_external_urls(content, current_file):
    """Replace external URLs with relative paths or remove them."""
    # Pattern to match http/https URLs and protocol-relative URLs
    url_pattern = r'(?:https?:)?//[^\s"\'<>)]+|https?://[^\s"\'<>)]+'
    
    def replace_url(url_str):
        """Replace a URL string with a local path or #."""
        # Handle protocol-relative URLs
        if url_str.startswith('//'):
            url_str = 'https:' + url_str
        
        try:
            parsed = urlparse(url_str)
        except:
            return '#'
        
        # If it's a link to one of our pages, convert to relative
        page_file = normalize_page_name(parsed.path)
        if page_file:
            return page_file
        
        # Check query parameters for page names too
        if parsed.query:
            page_file = normalize_page_name(parsed.query)
            if page_file:
                return page_file
        
        # If it's pointing to assets on the same domain, try to convert to relative
        if parsed.netloc and ('blackboard.com' in parsed.netloc or 'blackboardcdn.com' in parsed.netloc):
            # Extract path and try to make it relative
            path = parsed.path.strip('/')
            if path.startswith('webapps/'):
                # Skip - these are dynamic app paths
                return '#'
            # For favicon and other static assets, disable
            if 'favicon' in path.lower():
                return '#'
            # For other paths, return # to disable
            return '#'
        
        # For other external URLs, disable them
        return '#'
    
    # Replace URLs in href attributes
    def replace_href(match):
        url = match.group(1)
        # Skip if it's already a relative path or anchor
        if url.startswith('#') or url.startswith('.') or not (url.startswith('http') or url.startswith('//')):
            return match.group(0)
        return f'href="{replace_url(url)}"'
    
    content = re.sub(r'href=["\'](' + url_pattern + r')["\']', 
                     replace_href, 
                     content, flags=re.IGNORECASE)
    
    # Replace URLs in src attributes
    def replace_src(match):
        url = match.group(1)
        # Skip if it's already a relative path
        if url.startswith('.') or not (url.startswith('http') or url.startswith('//')):
            return match.group(0)
        return f'src="{replace_url(url)}"'
    
    content = re.sub(r'src=["\'](' + url_pattern + r')["\']', 
                     replace_src, 
                     content, flags=re.IGNORECASE)
    
    # Replace URLs in action attributes (forms)
    content = re.sub(r'action=["\'](' + url_pattern + r')["\']', 
                     lambda m: f'action="#"', 
                     content, flags=re.IGNORECASE)
    
    # Fix base href tags
    content = re.sub(r'<base\s+href=["\'][^"\']*["\']\s*>', 
                     '<base href=".">', 
                     content, flags=re.IGNORECASE)
    
    return content

def fix_relative_paths(content, current_file):
    """Fix relative paths to use correct _files folder structure."""
    current_dir = Path(current_file).parent
    file_stem = Path(current_file).stem
    
    # Fix paths that reference _files folders
    # Pattern: ./{filename}_files/ or {filename}_files/
    def fix_file_path(match):
        path = match.group(1)
        # If it's already pointing to the correct _files folder, keep it
        if f'{file_stem}_files' in path:
            return match.group(0)
        # Otherwise, try to fix it
        return match.group(0).replace(path, f'./{file_stem}_files/')
    
    # Fix relative paths in href, src, and other attributes
    content = re.sub(r'(href|src|action)=["\']\.?/([^"\']*_files/[^"\']*)["\']',
                     lambda m: f'{m.group(1)}="./{file_stem}_files/{m.group(2).split("/", 1)[-1]}"',
                     content, flags=re.IGNORECASE)
    
    return content

def remove_external_scripts(content):
    """Remove or disable external scripts, analytics, and tracking."""
    # Remove pendo analytics script tags
    content = re.sub(r'<script[^>]*pendo[^>]*>.*?</script>', '', content, flags=re.IGNORECASE | re.DOTALL)
    content = re.sub(r'<script[^>]*src=["\'][^"\']*pendo[^>]*>', '', content, flags=re.IGNORECASE)
    
    # Remove Google Analytics, tracking scripts
    tracking_patterns = [
        r'<script[^>]*google-analytics[^>]*>.*?</script>',
        r'<script[^>]*gtag[^>]*>.*?</script>',
        r'<script[^>]*ga\([^>]*>.*?</script>',
        r'<script[^>]*analytics[^>]*>.*?</script>',
        r'<script[^>]*tracking[^>]*>.*?</script>',
    ]
    
    for pattern in tracking_patterns:
        content = re.sub(pattern, '', content, flags=re.IGNORECASE | re.DOTALL)
    
    # Disable AngularJS navigation handlers that might redirect
    # Replace ng-click handlers that handle navigation
    content = re.sub(r'ng-click=["\']\$ctrl\.handleBaseLinkClick[^"\']*["\']',
                     'ng-click="return false;" onclick="return true;"',
                     content, flags=re.IGNORECASE)
    
    # Disable window.location redirects in inline scripts (more comprehensive)
    content = re.sub(r'window\.location\s*=\s*[^;]+;', 
                     '// window.location disabled for local prototype', 
                     content, flags=re.IGNORECASE)
    
    content = re.sub(r'location\.href\s*=\s*[^;]+;', 
                     '// location.href disabled for local prototype', 
                     content, flags=re.IGNORECASE)
    
    content = re.sub(r'location\.replace\s*\([^)]+\);', 
                     '// location.replace disabled for local prototype', 
                     content, flags=re.IGNORECASE)
    
    # Disable form submissions that would redirect
    content = re.sub(r'onsubmit=["\'][^"\']*["\']',
                     'onsubmit="return false;"',
                     content, flags=re.IGNORECASE)
    
    # Comment out or disable navigation in onclick handlers
    content = re.sub(r'onclick=["\']([^"\']*window\.location[^"\']*)["\']',
                     lambda m: f'onclick="return false; // Disabled: {m.group(1)}"',
                     content, flags=re.IGNORECASE)
    
    return content

def fix_navigation_links(content, current_file):
    """Fix navigation links to point to local HTML files."""
    current_filename = Path(current_file).name
    
    # Map AngularJS ui-sref routes to local HTML files
    ui_sref_mapping = {
        'base.institution-page': 'Institution Page.html',
        'base.profile': 'Profile.html',
        'base.recentActivity': 'Activity.html',
        'base.calendar': 'Calendar.html',
        'base.courses': 'Courses.html',
        'base.grades': 'Grades.html',
        'base.messages': 'Messages.html',
    }
    
    # Remove duplicate href attributes (keep the first one)
    # This handles cases where href appears multiple times in the same tag
    def remove_duplicate_hrefs(text):
        # Pattern to match tags with multiple href attributes
        def fix_tag(match):
            tag_content = match.group(1)
            # Find all href attributes
            hrefs = re.findall(r'href=["\']([^"\']*)["\']', tag_content, re.I)
            if len(hrefs) > 1:
                # Keep the first non-empty href, or the first one
                first_href = hrefs[0] if hrefs[0] else hrefs[1] if len(hrefs) > 1 else '#'
                # Remove all href attributes and add back just one
                tag_content = re.sub(r'\s*href=["\'][^"\']*["\']', '', tag_content, flags=re.I)
                return f'<{match.group(0)[1:].split()[0]} href="{first_href}"{tag_content}>'
            return match.group(0)
        
        # Match opening tags that might have duplicate hrefs
        text = re.sub(r'<a([^>]*href[^>]*href[^>]*)>', fix_tag, text, flags=re.IGNORECASE)
        return text
    
    content = remove_duplicate_hrefs(content)
    
    # Fix ui-sref attributes by ensuring they have correct href
    for ui_sref, filename in ui_sref_mapping.items():
        # Find <a> tags with this ui-sref
        pattern = rf'(<a[^>]*ui-sref=["\']{re.escape(ui_sref)}["\'][^>]*)>'
        def fix_ui_sref_link(match):
            tag_content = match.group(1)
            # Check if href already exists and is correct
            href_match = re.search(r'href=["\']([^"\']*)["\']', tag_content, re.I)
            if href_match:
                existing_href = href_match.group(1)
                # If it's already correct, keep it
                if filename in existing_href:
                    return match.group(0)
                # If current page, use #
                if filename == current_filename:
                    # Replace href with #
                    tag_content = re.sub(r'href=["\'][^"\']*["\']', 'href="#"', tag_content, flags=re.I)
                    return tag_content + '>'
                # Replace with correct filename
                tag_content = re.sub(r'href=["\'][^"\']*["\']', f'href="{filename}"', tag_content, flags=re.I)
                return tag_content + '>'
            else:
                # No href, add one (use # for current page)
                href_value = '#' if filename == current_filename else filename
                return tag_content + f' href="{href_value}">'
        
        content = re.sub(pattern, fix_ui_sref_link, content, flags=re.IGNORECASE)
    
    # Fix href="#" for current page in navigation
    # If href points to current file, change to #
    content = re.sub(
        rf'href=["\']{re.escape(current_filename)}["\']',
        'href="#"',
        content,
        flags=re.IGNORECASE
    )
    
    return content

def disable_forms(content):
    """Disable form submissions to prevent navigation."""
    # Add onsubmit="return false;" to all forms
    content = re.sub(r'<form([^>]*)>', 
                     r'<form\1 onsubmit="return false;">', 
                     content, flags=re.IGNORECASE)
    
    return content

def process_html_file(filepath):
    """Process a single HTML file."""
    print(f"Processing {filepath}...")
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_size = len(content)
        
        # Apply fixes
        content = fix_external_urls(content, filepath)
        content = fix_relative_paths(content, filepath)
        content = remove_external_scripts(content)
        content = fix_navigation_links(content, filepath)
        content = disable_forms(content)
        
        # Write back (use same encoding as read, but ensure UTF-8)
        with open(filepath, 'w', encoding='utf-8', errors='replace') as f:
            f.write(content)
        
        new_size = len(content)
        print(f"  OK Processed {filepath} ({original_size} -> {new_size} chars)")
        
    except Exception as e:
        print(f"  ERROR processing {filepath}: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main function to process all HTML files."""
    base_dir = Path(__file__).parent
    
    print("Starting HTML file processing...")
    print(f"Working directory: {base_dir}\n")
    
    for html_file in MAIN_HTML_FILES:
        filepath = base_dir / html_file
        if filepath.exists():
            process_html_file(filepath)
        else:
            print(f"  WARNING: File not found: {html_file}")
    
    print("\nProcessing complete!")
    print("\nNext steps:")
    print("1. Open the HTML files in a browser to test navigation")
    print("2. Check that all links work correctly")
    print("3. Verify that no external resources are being loaded")

if __name__ == "__main__":
    main()




