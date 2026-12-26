const { useEffect, useState } = React;

function App() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [whatsAppUrl, setWhatsAppUrl] = useState("");

  useEffect(() => {
    const items = document.querySelectorAll(".reveal");
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) entry.target.classList.add("visible");
      });
    }, { threshold: 0.15 });
    items.forEach(item => observer.observe(item));
    return () => observer.disconnect();
  }, []);

  const closeMenu = () => setMenuOpen(false);

  const submitEnquiry = event => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const message = [
      "Admission enquiry - The World Public School",
      `Parent / Student name: ${formData.get("name")}`,
      `Phone number: ${formData.get("phone")}`,
      `Class interested in: ${formData.get("class")}`,
      `Message: ${formData.get("message") || "Please contact me about admission."}`
    ].join("\n");
    setWhatsAppUrl(`https://wa.me/917654028773?text=${encodeURIComponent(message)}`);
    event.currentTarget.reset();
  };

  return (
    <React.Fragment>
      <header className="header">
        <a className="brand" href="#home" aria-label="The World Public School home" onClick={closeMenu}>
          <img src="./assets/school-emblem.png" alt="The World Public School logo" />
          <div><strong>The World</strong><span>Public School</span></div>
        </a>
        <button className="menu-button" aria-label="Toggle menu" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
          <span></span><span></span><span></span>
        </button>
        <nav className={menuOpen ? "nav open" : "nav"}>
          <a href="#home" onClick={closeMenu}>Home</a>
          <a href="#about" onClick={closeMenu}>About</a>
          <a href="#academics" onClick={closeMenu}>Academics</a>
          <a href="#admission" onClick={closeMenu}>Admissions</a>
          <a href="#contact" onClick={closeMenu}>Contact</a>
        </nav>
        <a className="header-cta" href="#admission">Admission enquiry <span>→</span></a>
      </header>

      <main>
        <section className="hero" id="home">
          <div className="hero-copy reveal">
            <p className="eyebrow">Education • Character • Excellence</p>
            <h1>Learn today.<br /><em>Lead tomorrow.</em></h1>
            <p>Welcome to The World Public School, Karmouni. We help every child learn with confidence and grow with strong values.</p>
            <div className="hero-actions">
              <a className="button primary" href="#admission">Admission enquiry <span>→</span></a>
              <a className="button text" href="#about">Discover our school</a>
            </div>
          </div>
          <div className="hero-image reveal">
            <div className="hero-logo-wrap">
              <img className="hero-logo" src="./assets/school-emblem.png" alt="The World Public School logo: hands holding a globe" />
            </div>
          </div>
        </section>

        <section className="highlights" aria-label="School highlights">
          <article><strong>Nursery</strong><span>Play-based learning</span></article>
          <article><strong>Primary</strong><span>Strong foundations</span></article>
          <article><strong>Middle</strong><span>Skill development</span></article>
          <article><strong>Senior</strong><span>Career readiness</span></article>
        </section>

        <section className="about section" id="about">
          <div className="principal-image reveal">
            <img src="./assets/principal-manoj-kumar-transparent.png" alt="Er. Manoj Kumar, Principal" />
          </div>
          <div className="about-copy reveal">
            <p className="eyebrow">From the Principal's Desk</p>
            <h2>Growing minds.<br /><em>Building character.</em></h2>
            <p>At The World Public School, we believe that quality education creates confident learners and responsible citizens. Our school provides a caring environment for academic growth, discipline and character development.</p>
            <div className="principal-name"><strong>Er. Manoj Kumar</strong><span>Principal</span></div>
          </div>
        </section>

        <section className="academics section" id="academics">
          <div className="section-heading reveal">
            <div><p className="eyebrow">Our academics</p><h2>Learning at every <em>stage</em></h2></div>
            <p>Clear learning paths with attention to curiosity, confidence and each child's progress.</p>
          </div>
          <div className="class-grid">
            {[
              ["01", "Primary School", "Strong basics in language, mathematics and discovery."],
              ["02", "Middle School", "Practical learning that builds independent thinking."],
              ["03", "Senior School", "Focused preparation for examinations and future study."]
            ].map(([number, title, text]) => (
              <article className="class-card reveal" key={title}>
                <span>{number}</span><h3>{title}</h3><p>{text}</p>
                <a href="#admission">Enquire now →</a>
              </article>
            ))}
          </div>
        </section>

        <section className="admission section" id="admission">
          <div className="admission-copy reveal">
            <p className="eyebrow">Admissions open</p>
            <h2>Your child's journey<br /><em>starts here.</em></h2>
            <p>For admissions or to arrange a school visit, submit the enquiry form. Our team will contact you.</p>
          </div>
          <div className="admission-visual reveal">
            <img src="./assets/world-hands.png" alt="Education for the world" />
          </div>
        </section>

        <section className="contact section" id="contact">
          <div className="contact-copy reveal">
            <p className="eyebrow">Get in touch</p>
            <h2>Admission <em>enquiry</em></h2>
            <div className="contact-lines">
              <p><span>Address</span><strong>Karmouni, Gaya, Bihar</strong></p>
            </div>
          </div>
          <form className="contact-form reveal" onSubmit={submitEnquiry}>
            <label>Parent / Student name<input name="name" required placeholder="Enter name" /></label>
            <label>Phone number<input name="phone" required placeholder="+91" /></label>
            <label>Class interested in
              <select name="class"><option>Nursery</option><option>Primary School</option><option>Middle School</option><option>Senior School</option></select>
            </label>
            <label>Message<textarea name="message" rows="3" placeholder="Write your question"></textarea></label>
            <button className="button primary" type="submit">Send enquiry <span>→</span></button>
            {whatsAppUrl && <p className="success" role="status">Your enquiry is ready. <a href={whatsAppUrl} target="_blank" rel="noopener noreferrer">Open WhatsApp to send it →</a></p>}
          </form>
        </section>
      </main>

      <footer>
        <div className="footer-brand"><img src="./assets/school-emblem.png" alt="" /><strong>The World Public School</strong></div>
        <p>Karmouni, Gaya, Bihar</p>
        <p>© 2026 The World Public School</p>
      </footer>
    </React.Fragment>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
