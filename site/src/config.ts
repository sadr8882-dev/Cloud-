// ======================================================================
//  ALL SITE CONTENT LIVES HERE. Edit texts and requisites only in this file.
//  Все тексты и реквизиты сайта — здесь.
// ======================================================================

export type Requisite = {
  title: string;
  subtitle?: string;
  /** Copied on click (spaces are removed) */
  value: string;
  /** Show a button-link instead of copy (PayPal, Boosty…) */
  link?: string;
  /** Show a QR code of the value */
  qr?: boolean;
  icon?: string;
  accent?: string;
  note?: string;
};

export const site = {
  handle: "qu1tebanana",
  name: "Justbanana",
  instagram: "https://www.instagram.com/qu1tebanana/",
  avatar: "ig/avatar.jpg",

  title: "Give a banana a dollar",
  tagline:
    "I make silly banana reels. If one of them made you smile — toss a dollar in the jar. That's it. That's the whole deal 🍌",
  ctaLabel: "Give $1",

  marquee: "JUST $1 🍌 NO PRESSURE 🍌 BANANA APPROVED 🍌",

  about: {
    heading: "Who is this banana?",
    text:
      "Hi, I'm Justbanana. I post short, dumb, wholesome videos about life as a banana. No ads, no sponsors — just me and my peel. Every dollar helps me make more reels and, one day, the biggest banana video Instagram has ever seen.",
  },

  // Real numbers from Instagram. Update when they grow.
  stats: [
    { value: 459, suffix: "", label: "followers on Instagram" },
    { value: 16.8, suffix: "K", label: "likes on my top reel" },
    { value: 1, prefix: "$", suffix: "", label: "is all I'm asking" },
  ] as { value: number; prefix?: string; suffix: string; label: string }[],

  posts: [
    { img: "ig/reel1.jpg", url: "https://www.instagram.com/reel/Dgq3xXFhIyx/", caption: "Rate my outfit 1-10 😎🍌" },
    { img: "ig/reel2.jpg", url: "https://www.instagram.com/reel/Dgqij3GoVeF/", caption: "Things nobody tells you about bananas 🍌" },
    { img: "ig/post3.jpg", url: "https://www.instagram.com/p/DgqEOReCTGV/", caption: "Just $1 🙏🏻" },
  ],

  // Goal. raised = what you really got (update by hand). goal: 0 hides the block.
  goal: { raised: 0, goal: 1000, currency: "$", label: "Banana jar" },

  usesHeading: "Where your dollar goes",
  uses: [
    { icon: "🎬", title: "More reels", text: "Time and energy to post more often." },
    { icon: "📱", title: "Better gear", text: "A proper camera, light and mic, so the banana looks its best." },
    { icon: "🎭", title: "Props & costumes", text: "Tiny sunglasses, outfits and everything that makes it funnier." },
    { icon: "🚀", title: "The big video", text: "One huge, ridiculous banana video. Supporters go in the credits." },
  ],

  requisites: [
    {
      title: "Visa card",
      subtitle: "Transfer by card number",
      value: "4790 9122 1801 8952",
      icon: "💳",
      accent: "#7a4b00",
    },
    {
      title: "USDT · TRC-20",
      subtitle: "Tron network",
      value: "TLKALAjXhNi9WDF6UCcqBtBEPDgTugywsZ",
      qr: true,
      icon: "₮",
      accent: "#0f9d6b",
      note: "Send only USDT on the TRC-20 network. Other networks or coins will be lost.",
    },
  ] as Requisite[],

  thanks: "Thank you, you're a real one 💛",
};
