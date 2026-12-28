const { useEffect, useState } = React;
const schoolWhatsAppNumber = "917654028773";

function FacilityIllustration({ type }) {
  const scenes = {
    playground: (
      <>
        <circle cx="193" cy="27" r="13" fill="#ffc857" />
        <path d="M0 88 Q55 63 110 88 T240 82 V132 H0Z" fill="#83c98b" />
        <path d="M25 90V50h38v40M25 58h38M25 72h38M30 50l12-12 12 12" fill="none" stroke="#e97459" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M171 87V56h42v31M171 64h42M171 76h42" fill="none" stroke="#4c83bd" strokeWidth="4" strokeLinecap="round" />
        <circle cx="122" cy="101" r="10" fill="#fff" /><path d="m122 91 5 7-3 12h-5l-3-12Zm-9 5 8 1m9 4-8-2" fill="#263f63" />
      </>
    ),
    science: (
      <>
        <rect x="25" y="20" width="190" height="92" rx="8" fill="#fff" />
        <path d="M47 37h48M47 45h48M47 53h48" stroke="#d7e2ee" strokeWidth="4" strokeLinecap="round" />
        <path d="M137 34v23l-17 31a8 8 0 0 0 7 12h37a8 8 0 0 0 7-12l-17-31V34m-17 0h18m-39 49h43" fill="#dff5ee" stroke="#4a8f82" strokeWidth="4" strokeLinejoin="round" />
        <path d="m132 74 15 5 15-5m-32 17h35" fill="none" stroke="#49b99e" strokeWidth="5" strokeLinecap="round" />
        <circle cx="145" cy="85" r="3" fill="#fff" /><circle cx="154" cy="82" r="2.5" fill="#fff" />
      </>
    ),
    computer: (
      <>
        <path d="M26 96h188" stroke="#8f7156" strokeWidth="8" strokeLinecap="round" />
        <rect x="42" y="28" width="65" height="51" rx="5" fill="#253c5b" />
        <rect x="48" y="34" width="53" height="37" rx="2" fill="#9ad8ee" />
        <path d="M74 79v12m-14 0h28" stroke="#536f90" strokeWidth="5" strokeLinecap="round" />
        <rect x="132" y="28" width="65" height="51" rx="5" fill="#253c5b" />
        <rect x="138" y="34" width="53" height="37" rx="2" fill="#b4e2d7" />
        <path d="M164 79v12m-14 0h28" stroke="#536f90" strokeWidth="5" strokeLinecap="round" />
        <path d="M30 108h180" stroke="#d6e4ef" strokeWidth="5" strokeLinecap="round" />
      </>
    ),
    library: (
      <>
        <rect x="30" y="21" width="180" height="94" rx="6" fill="#8a644c" />
        <path d="M30 53h180M30 84h180" stroke="#e4c69c" strokeWidth="5" />
        <path d="M43 29h19v23H43zm27 0h14v23H70zm22 0h22v23H92zm31 0h15v23h-15zm25 0h22v23h-22zm31 0h19v23h-19z" fill="#ef8d68" />
        <path d="M42 59h15v23H42zm23 0h22v23H65zm30 0h16v23H95zm25 0h22v23h-22zm31 0h15v23h-15zm24 0h25v23h-25z" fill="#f4c95d" />
        <path d="M43 90h24v24H43zm32 0h15v24H75zm24 0h23v24H99zm32 0h15v24h-15zm24 0h26v24h-26z" fill="#76b8aa" />
      </>
    ),
    transport: (
      <>
        <path d="M32 43q3-14 19-14h122q14 0 20 14l13 30v27H27V66Z" fill="#f2bd4c" stroke="#d9952d" strokeWidth="4" strokeLinejoin="round" />
        <path d="M47 39h39v27H40zm48 0h39v27H95zm48 0h27q10 0 14 11l6 16h-47z" fill="#cceaf2" />
        <path d="M28 74h177M48 84h136" stroke="#fff0c4" strokeWidth="4" />
        <circle cx="62" cy="98" r="13" fill="#34445c" /><circle cx="62" cy="98" r="5" fill="#dce5ee" />
        <circle cx="168" cy="98" r="13" fill="#34445c" /><circle cx="168" cy="98" r="5" fill="#dce5ee" />
        <path d="M34 69h11m150 0h10" stroke="#fff" strokeWidth="5" strokeLinecap="round" />
      </>
    ),
    cctv: (
      <>
        <path d="M76 17v35m0 0h85" stroke="#657b98" strokeWidth="7" strokeLinecap="round" />
        <path d="m112 45 47-14q7-2 10 5l7 20q2 7-5 9l-47 14z" fill="#536c8a" />
        <path d="m128 48 31-9 6 19-31 9z" fill="#b9d5e6" />
        <circle cx="165" cy="53" r="8" fill="#2a4563" /><circle cx="165" cy="53" r="3" fill="#8dd9f0" />
        <path d="M76 111h103" stroke="#c4d1de" strokeWidth="8" strokeLinecap="round" />
        <path d="M48 84q28-14 56 0m-47 12q19-9 39 0" fill="none" stroke="#8bbbd0" strokeWidth="4" strokeLinecap="round" />
      </>
    ),
    smart: (
      <>
        <rect x="30" y="19" width="180" height="81" rx="7" fill="#314965" />
        <rect x="38" y="27" width="164" height="65" rx="3" fill="#d6f0ef" />
        <path d="M56 73h31V49H56zm0-30h31m-15 0v30" fill="none" stroke="#59a99e" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
        <path d="m111 74 18-25 18 25m-27-11h19m12 11h25" fill="none" stroke="#6c89c1" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M105 101v11m30-11v11m-43 0h56" stroke="#657b98" strokeWidth="5" strokeLinecap="round" />
        <circle cx="181" cy="40" r="5" fill="#f1bc4f" />
      </>
    ),
    water: (
      <>
        <path d="M113 19q-22 30-22 44a22 22 0 0 0 44 0q0-14-22-44" fill="#70c5e3" />
        <path d="M45 81h48v31H45z" fill="#f7ffff" stroke="#6b9db0" strokeWidth="4" />
        <path d="M55 81V54h28v27m-28-17h28" fill="#c8ebf4" stroke="#6b9db0" strokeWidth="4" strokeLinejoin="round" />
        <path d="M93 91h12v9H93m0 0v8" fill="none" stroke="#6b9db0" strokeWidth="4" strokeLinecap="round" />
        <path d="M151 78h45v34h-45z" fill="#d9f2f5" stroke="#6b9db0" strokeWidth="4" />
        <path d="M159 89h29m-29 9h20" stroke="#9bcbd6" strokeWidth="4" strokeLinecap="round" />
      </>
    ),
    toilets: (
      <>
        <rect x="58" y="17" width="124" height="99" rx="5" fill="#fff" stroke="#95adc0" strokeWidth="4" />
        <path d="M74 34h38v82H74z" fill="#d8edf3" />
        <circle cx="102" cy="75" r="3" fill="#55718b" />
        <path d="M131 52h36v17h-36zm5 17v11q0 10 13 10t13-10V69m-20 21v12h15V90" fill="#fff" stroke="#6396a9" strokeWidth="4" strokeLinejoin="round" />
        <path d="M139 52v-8h20v8" fill="none" stroke="#6396a9" strokeWidth="4" strokeLinecap="round" />
      </>
    ),
    firstaid: (
      <>
        <rect x="45" y="42" width="150" height="72" rx="12" fill="#f2756b" />
        <path d="M93 42V30q0-8 9-8h36q9 0 9 8v12" fill="none" stroke="#c85050" strokeWidth="8" />
        <path d="M113 58h16v15h16v16h-16v15h-16V89H97V73h16z" fill="#fff" />
        <path d="M31 113h178" stroke="#e3b6aa" strokeWidth="5" strokeLinecap="round" />
      </>
    )
  };
  const backgrounds = {
    playground: "#e7f3ff", science: "#e8f6f1", computer: "#e8f1fb", library: "#f6eee5",
    transport: "#fff4d6", cctv: "#edf1f7", smart: "#e9f4f2", water: "#e9f7fb",
    toilets: "#eef5f8", firstaid: "#fff0ed"
  };

  return (
    <svg className="facility-illustration" viewBox="0 0 240 132" aria-hidden="true" focusable="false">
      <rect width="240" height="132" rx="8" fill={backgrounds[type]} />
      {scenes[type]}
    </svg>
  );
}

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
    setWhatsAppUrl(`https://wa.me/${schoolWhatsAppNumber}?text=${encodeURIComponent(message)}`);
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
          <a href="#facilities" onClick={closeMenu}>Facilities</a>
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
          <article><strong>Nursery</strong><span>Pre-primary learning</span></article>
          <article><strong>Classes 1–5</strong><span>Primary education</span></article>
          <article><strong>Classes 6–8</strong><span>CBSE curriculum</span></article>
          <article><strong>Classes 9–10</strong><span>BSEB curriculum</span></article>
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
            <div><p className="eyebrow">Our academics</p><h2>School <em>curriculum</em></h2></div>
            <p>CBSE up to Class 8, and BSEB for Classes 9 and 10.</p>
          </div>
          <div className="class-grid">
            {[
              ["01", "Up to Class 8", "CBSE curriculum"],
              ["02", "Classes 9–10", "BSEB curriculum"]
            ].map(([number, title, text]) => (
              <article className="class-card reveal" key={title}>
                <span>{number}</span><h3>{title}</h3><p>{text}</p>
                <a href="#admission">Enquire now →</a>
              </article>
            ))}
          </div>
        </section>

        <section className="facilities section" id="facilities">
          <div className="section-heading reveal">
            <div><p className="eyebrow">Around our school</p><h2>School <em>facilities</em></h2></div>
            <p>A supportive environment for learning, activities and student wellbeing.</p>
          </div>
          <div className="facilities-grid">
            {[
              ["playground", "Playground / Sports Ground"],
              ["science", "Science Lab"],
              ["computer", "Computer Lab"],
              ["library", "Library"],
              ["transport", "School Transport"],
              ["cctv", "CCTV Security"],
              ["smart", "Smart Classrooms"],
              ["water", "Safe Drinking Water"],
              ["toilets", "Clean Toilets"],
              ["firstaid", "First Aid / Medical Room"]
            ].map(([type, title]) => (
              <article className="facility-card reveal" key={title}>
                <FacilityIllustration type={type} />
                <h3>{title}</h3>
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
              <p><span>Address</span><strong>Vill-Karmouni, P.O. Sadeokhap, P.S. Dobhi, Gaya, Bihar 824234</strong></p>
              <p><span>Email</span><strong><a href="mailto:theworldpublicschoolkarmouni@gmail.com">theworldpublicschoolkarmouni@gmail.com</a></strong></p>
            </div>
            <div className="contact-actions">
              <a className="button primary" href={`https://wa.me/${schoolWhatsAppNumber}?text=${encodeURIComponent("Namaste, mujhe admission ke baare mein jaankari chahiye.")}`} target="_blank" rel="noopener noreferrer">WhatsApp enquiry <span>→</span></a>
              <a className="button text" href={"https://maps.google.com/maps?q=24.56515,84.92257&z=15"} target="_blank" rel="noopener noreferrer">Find us on Maps <span>→</span></a>
            </div>
          </div>
          <form className="contact-form reveal" onSubmit={submitEnquiry}>
            <label>Parent / Student name<input name="name" required placeholder="Enter name" /></label>
            <label>Phone number<input name="phone" required placeholder="+91" /></label>
            <label>Class interested in
              <select name="class" defaultValue="" required>
                <option value="" disabled>Select a class</option>
                <option>Nursery</option>
                <option>Class 1 — CBSE</option>
                <option>Class 2 — CBSE</option>
                <option>Class 3 — CBSE</option>
                <option>Class 4 — CBSE</option>
                <option>Class 5 — CBSE</option>
                <option>Class 6 — CBSE</option>
                <option>Class 7 — CBSE</option>
                <option>Class 8 — CBSE</option>
                <option>Class 9 — BSEB</option>
                <option>Class 10 — BSEB</option>
              </select>
            </label>
            <label>Message<textarea name="message" rows="3" placeholder="Write your question"></textarea></label>
            <button className="button primary" type="submit">Send enquiry <span>→</span></button>
            {whatsAppUrl && <p className="success" role="status">Your enquiry is ready. <a href={whatsAppUrl} target="_blank" rel="noopener noreferrer">Open WhatsApp to send it →</a></p>}
          </form>
        </section>
      </main>

      <footer>
        <div className="footer-brand"><img src="./assets/school-emblem.png" alt="" /><strong>The World Public School</strong></div>
        <p>Vill-Karmouni, P.O. Sadeokhap, P.S. Dobhi, Gaya, Bihar 824234</p>
        <p>© 2026 The World Public School</p>
      </footer>
    </React.Fragment>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
