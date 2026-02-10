---
name: frontend-layout
description: Build responsive pages, reusable components, layouts, and styling for modern web applications.
---

# Frontend Layout & Components

## Instructions

1. **Page Structure**
   - Use semantic HTML (`<header>`, `<main>`, `<footer>`)
   - Organize sections clearly (Hero, Features, Footer)
   - Ensure responsive breakpoints (mobile, tablet, desktop)

2. **Components**
   - Create reusable components (Navbar, Card, Button)
   - Pass props or use state for dynamic content
   - Maintain consistent spacing, typography, and color palette

3. **Styling**
   - Use CSS, CSS-in-JS, or Tailwind classes
   - Follow mobile-first approach
   - Use flexbox or grid for layouts
   - Apply hover/focus effects for interactive elements

4. **Best Practices**
   - Keep components small and reusable
   - Use consistent naming conventions
   - Avoid inline styles unless dynamic
   - Test responsiveness on multiple screen sizes

## Example Structure
```html
<!-- Page Layout -->
<header class="navbar">
  <nav>
    <a href="#" class="logo">Logo</a>
    <ul class="nav-links">
      <li><a href="#features">Features</a></li>
      <li><a href="#contact">Contact</a></li>
    </ul>
  </nav>
</header>

<main class="page-content">
  <!-- Hero Component -->
  <section class="hero">
    <div class="hero-content">
      <h1 class="headline">Build Stunning Frontend</h1>
      <p class="subtext">Reusable components and layouts made easy</p>
      <button class="cta-button">Get Started</button>
    </div>
  </section>

  <!-- Features Component -->
  <section id="features" class="features">
    <div class="feature-card">Feature 1</div>
    <div class="feature-card">Feature 2</div>
    <div class="feature-card">Feature 3</div>
  </section>
</main>

<footer class="footer">
  <p>&copy; 2026 Your Company</p>
</footer>
