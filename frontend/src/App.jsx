import { useEffect, useMemo, useState } from "react";
import axios from "axios";

const API_URL = "https://twiggy-genie-backend.onrender.com";

const categories = [
  "All",
  "South Indian",
  "North Indian",
  "Chinese",
  "Biryani",
  "Healthy",
];

export default function App() {
  const [restaurants, setRestaurants] = useState([]);
  const [search, setSearch] = useState("");
  const [city, setCity] = useState("All");
  const [category, setCategory] = useState("All");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [menu, setMenu] = useState([]);

  const [menuLoading, setMenuLoading] = useState(false);

  const [menuError, setMenuError] = useState("");
  const [showAuth, setShowAuth] = useState(false);
  const [authMode, setAuthMode] = useState("login");
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");
  const [currentUser, setCurrentUser] = useState(null);
  const [cart, setCart] = useState([]);
  const [cartLoading, setCartLoading] = useState(false);
  const [cartError, setCartError] = useState("");
  const [cartMessage, setCartMessage] = useState("");
  // Twiggy Genie AI Chat
  const [chatMessages, setChatMessages] = useState([
    {
      role: "assistant",
      content: "Hey! I'm Twiggy Genie AI 🍽️ What are you craving today?",
    },
  ]);

  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState("");

  const [authForm, setAuthForm] = useState({
    name: "",
    email: "",
    password: "",
    city: "Bengaluru",
    address: "",
  });
  useEffect(() => {
    async function fetchRestaurants() {
      try {
        const token = localStorage.getItem("twiggy_token");

        const response = await axios.get(`${API_URL}/api/restaurants`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        setRestaurants(response.data);
      } catch (err) {
        console.error(err);
        setError("Unable to load restaurants. Check your backend.");
      } finally {
        setLoading(false);
      }
    }

    fetchRestaurants();
  }, []);
  useEffect(() => {
    async function restoreSession() {
      const token = localStorage.getItem("twiggy_token");

      if (!token) return;

      try {
        const response = await axios.get(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        setCurrentUser(response.data);
      } catch (error) {
        console.error("Session restore failed:", error);
        localStorage.removeItem("twiggy_token");
        setCurrentUser(null);
      }
    }

    restoreSession();
  }, []);

  const cities = useMemo(
    () => ["All", ...new Set(restaurants.map((r) => r.city).filter(Boolean))],
    [restaurants],
  );

  const filteredRestaurants = restaurants.filter((restaurant) => {
    const query = search.toLowerCase();

    const matchesSearch =
      restaurant.name?.toLowerCase().includes(query) ||
      restaurant.cuisine?.toLowerCase().includes(query) ||
      restaurant.city?.toLowerCase().includes(query);

    const matchesCity = city === "All" || restaurant.city === city;

    const matchesCategory =
      category === "All" ||
      restaurant.cuisine?.toLowerCase() === category.toLowerCase();

    return matchesSearch && matchesCity && matchesCategory;
  });

  async function openMenu(restaurant) {
    setSelectedRestaurant(restaurant);
    setMenu([]);
    setMenuError("");
    setMenuLoading(true);

    try {
      const response = await axios.get(
        `${API_URL}/restaurants/${restaurant.id}/menu`,
      );

      const menuItems = response.data.menu;

      setMenu(Array.isArray(menuItems) ? menuItems : []);
    } catch (err) {
      console.error("Menu loading error:", err);
      setMenuError("Unable to load this menu. Please try again.");
    } finally {
      setMenuLoading(false);
    }
  }

  function closeMenu() {
    setSelectedRestaurant(null);
    setMenu([]);
    setMenuError("");
  }

  async function addToCart(dish) {
    console.log("ADD TO CART CLICKED:", dish);

    const token = localStorage.getItem("twiggy_token");
    console.log("TOKEN EXISTS:", Boolean(token));

    if (!token) {
      console.log("No login token found. Opening login.");

      setAuthMode("login");
      setAuthError("Please login before adding items to your cart.");
      setShowAuth(true);
      return;
    }

    setCartLoading(true);
    setCartError("");
    setCartMessage("");

    try {
      console.log("SENDING CART REQUEST...");

      const addResponse = await axios.post(
        `${API_URL}/cart/add/${dish.id}`,
        null,
        {
          params: { quantity: 1 },
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      console.log("ADD RESPONSE:", addResponse.data);

      const cartResponse = await axios.get(`${API_URL}/cart/`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      console.log("CART RESPONSE:", cartResponse.data);

      setCart(cartResponse.data.items || []);
      setCartMessage(`${dish.name} added to cart!`);
    } catch (error) {
      console.error(
        "CART ERROR:",
        error.response?.status,
        error.response?.data || error.message,
      );

      const detail = error.response?.data?.detail;

      setCartError(
        typeof detail === "string" ? detail : "Unable to add item to cart.",
      );
    } finally {
      setCartLoading(false);
    }
  }

  async function handleAuth(event) {
    event.preventDefault();
    setAuthLoading(true);
    setAuthError("");

    try {
      if (authMode === "register") {
        await axios.post(`${API_URL}/auth/register`, {
          name: authForm.name,
          email: authForm.email,
          password: authForm.password,
          city: authForm.city,
          address: authForm.address,
          diet: "any",
          allergens: [],
          budget: 500,
        });
      }

      const response = await axios.post(`${API_URL}/auth/login`, {
        email: authForm.email,
        password: authForm.password,
      });

      const token = response.data.access_token;

      const profile = await axios.get(`${API_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      setCurrentUser(profile.data);
      localStorage.setItem("twiggy_token", token);
      setShowAuth(false);
    } catch (error) {
      console.error("Authentication error:", error.response?.data);

      const detail = error.response?.data?.detail;

      let message = "Authentication failed. Please try again.";

      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail)) {
        message = detail
          .map((item) => `${item.loc?.join(".")}: ${item.msg}`)
          .join(", ");
      } else if (detail) {
        message = JSON.stringify(detail);
      }

      setAuthError(message);
    } finally {
      setAuthLoading(false);
    }
  }
  const sendChatMessage = async () => {
    const message = chatInput.trim();

    if (!message || chatLoading) return;

    const token = localStorage.getItem("twiggy_token");

    if (!token) {
      setChatError("Please login to use Twiggy Genie AI.");
      return;
    }

    const updatedMessages = [
      ...chatMessages,
      { role: "user", content: message },
    ];

    setChatMessages(updatedMessages);
    setChatInput("");
    setChatLoading(true);
    setChatError("");

    try {
      const response = await axios.post(
        `${API_URL}/ai/chat`,
        {
          message,
          history: updatedMessages.slice(1),
          confirm_order: false,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: response.data.reply || "I couldn't generate a response.",
        },
      ]);
    } catch (err) {
      console.error("Twiggy AI error:", err);

      setChatError(
        err.response?.data?.detail ||
          "Unable to connect to Twiggy AI. Please try again.",
      );
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0c0a14] text-white">
      <nav className="flex items-center justify-between border-b border-white/10 px-6 py-5 md:px-12">
        <h1 className="text-2xl font-bold text-purple-400">🍔 Twiggy Genie</h1>

        <div className="flex items-center gap-6 text-sm text-gray-300">
          <a href="#restaurants" className="hover:text-purple-400">
            Restaurants
          </a>
          <a href="#about" className="hover:text-purple-400">
            About
          </a>
          <button
            onClick={() => {
              setAuthMode("login");
              setAuthError("");
              setShowAuth(true);
            }}
            className="rounded-full bg-purple-600 px-5 py-2 hover:bg-purple-700"
          >
            {currentUser ? currentUser.name : "Login"}
          </button>
        </div>
      </nav>

      <main className="mx-auto max-w-6xl px-6 py-16">
        <section className="text-center">
          <p className="mb-4 text-sm font-semibold tracking-[0.3em] text-purple-400">
            YOUR PERSONAL FOOD ASSISTANT
          </p>

          <h2 className="text-4xl font-bold leading-tight md:text-6xl">
            Cravings meet
            <span className="text-purple-400"> intelligence.</span>
          </h2>

          <p className="mx-auto mt-5 max-w-xl text-gray-400">
            Discover delicious meals, explore restaurants and order your
            favourites with Twiggy Genie AI.
          </p>

          <div className="mx-auto mt-8 flex max-w-xl rounded-xl border border-white/10 bg-white/5 p-2">
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search restaurants, cuisines or cities..."
              className="min-w-0 flex-1 bg-transparent px-4 text-white outline-none placeholder:text-gray-500"
            />
            <button
              onClick={() =>
                document.getElementById("restaurants")?.scrollIntoView({
                  behavior: "smooth",
                })
              }
              className="rounded-lg bg-purple-600 px-5 py-3 font-semibold hover:bg-purple-700"
            >
              Search
            </button>
          </div>
        </section>

        <section id="restaurants" className="mt-20">
          <p className="text-sm text-purple-400">EXPLORE</p>

          <h3 className="mt-2 text-3xl font-bold">Discover restaurants</h3>

          <p className="mt-2 text-sm text-gray-400">
            Showing {filteredRestaurants.length} of {restaurants.length}{" "}
            restaurants
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <label className="text-sm text-gray-400">Choose city:</label>

            <select
              value={city}
              onChange={(event) => setCity(event.target.value)}
              className="rounded-lg border border-white/10 bg-[#171322] px-4 py-3 text-white outline-none"
            >
              {cities.map((item) => (
                <option key={item} value={item}>
                  {item === "All" ? "All cities" : item}
                </option>
              ))}
            </select>
          </div>

          <div className="mt-6 flex flex-wrap gap-2">
            {categories.map((item) => (
              <button
                key={item}
                onClick={() => setCategory(item)}
                className={`rounded-full px-4 py-2 text-sm ${
                  category === item
                    ? "bg-purple-600 text-white"
                    : "border border-white/10 text-gray-300 hover:border-purple-500"
                }`}
              >
                {item}
              </button>
            ))}
          </div>

          {loading && (
            <p className="py-12 text-center text-gray-400">
              Loading restaurants...
            </p>
          )}

          {error && (
            <p className="mt-8 rounded-xl border border-red-500/30 bg-red-500/10 p-5 text-center text-red-300">
              {error}
            </p>
          )}

          {!loading && !error && (
            <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {filteredRestaurants.map((restaurant) => (
                <article
                  key={restaurant.id}
                  className="overflow-hidden rounded-2xl border border-white/10 bg-[#171322] transition hover:-translate-y-1 hover:border-purple-500/60"
                >
                  <div className="flex h-36 items-center justify-center bg-gradient-to-br from-purple-900/70 to-[#24152e] text-6xl">
                    🍽️
                  </div>

                  <div className="p-5">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h4 className="font-bold">{restaurant.name}</h4>
                        <p className="mt-1 text-sm text-gray-400">
                          {restaurant.cuisine}
                        </p>
                      </div>

                      <span className="whitespace-nowrap text-sm text-green-400">
                        ★ {Number(restaurant.rating).toFixed(1)}
                      </span>
                    </div>

                    <p className="mt-3 text-sm text-gray-400">
                      📍 {restaurant.city}
                    </p>

                    <div className="mt-4 flex items-center justify-between">
                      <span
                        className={`rounded-full px-3 py-1 text-xs ${
                          restaurant.is_open
                            ? "bg-green-500/10 text-green-400"
                            : "bg-red-500/10 text-red-400"
                        }`}
                      >
                        {restaurant.is_open ? "Open" : "Closed"}
                      </span>

                      <span className="text-xs text-gray-400">
                        Price band: {restaurant.price_band}
                      </span>
                    </div>

                    <button
                      onClick={() => openMenu(restaurant)}
                      disabled={!restaurant.is_open}
                      className="mt-5 w-full rounded-lg border border-purple-500/50 py-2 text-sm text-purple-300 hover:bg-purple-600 hover:text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      {restaurant.is_open
                        ? "Explore menu →"
                        : "Currently closed"}
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}

          {!loading && !error && filteredRestaurants.length === 0 && (
            <p className="mt-12 text-center text-gray-400">
              No matching restaurants found.
            </p>
          )}
        </section>

        <section
          id="about"
          className="mt-20 rounded-3xl border border-purple-500/20 bg-purple-900/10 p-8 text-center"
        >
          <h3 className="text-2xl font-bold">Meet your AI food companion</h3>
          <p className="mt-3 text-gray-400">
            Powered by Ollama, MCP tools and Twiggy Commerce API.
          </p>
        </section>
      </main>

      {selectedRestaurant && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4"
          onClick={closeMenu}
        >
          <div
            className="max-h-[85vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-purple-500/30 bg-[#171322] p-6 shadow-2xl"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-sm text-purple-400">RESTAURANT MENU</p>
                <h3 className="mt-2 text-2xl font-bold">
                  {selectedRestaurant.name}
                </h3>
                <p className="mt-1 text-sm text-gray-400">
                  {selectedRestaurant.city} · {selectedRestaurant.cuisine}
                </p>
              </div>

              <button
                onClick={closeMenu}
                className="rounded-lg border border-white/10 px-3 py-2 text-gray-300 hover:bg-white/10"
              >
                ✕
              </button>
            </div>

            {menuLoading && (
              <p className="py-12 text-center text-gray-400">Loading menu...</p>
            )}

            {menuError && (
              <p className="mt-6 rounded-lg bg-red-500/10 p-4 text-red-300">
                {menuError}
              </p>
            )}

            {!menuLoading && !menuError && menu.length > 0 && (
              <div className="mt-6 space-y-3">
                {menu.map((dish) => (
                  <div
                    key={dish.id}
                    className="flex items-center justify-between gap-4 rounded-xl border border-white/10 bg-white/5 p-4"
                  >
                    <div>
                      <h4 className="font-semibold">{dish.name}</h4>

                      <p className="mt-1 text-xs text-gray-400">
                        {dish.veg_type === "veg"
                          ? "🟢 Vegetarian"
                          : "🔴 Non-vegetarian"}
                        {" · "}Spice level: {dish.spice_level}
                      </p>

                      <p className="mt-1 text-xs text-gray-400">
                        Preparation: {dish.prep_minutes} min
                        {" · "}★ {dish.rating}
                      </p>
                    </div>

                    <div className="flex flex-col items-end gap-3">
                      <span className="whitespace-nowrap font-bold text-purple-300">
                        ₹{Number(dish.price).toFixed(2)}
                      </span>

                      <button
                        onClick={() => addToCart(dish)}
                        disabled={cartLoading}
                        className="rounded-lg bg-purple-600 px-4 py-2 text-sm font-semibold text-white hover:bg-purple-700 disabled:opacity-50"
                      >
                        {cartLoading ? "Adding..." : "+ Add"}
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {cartMessage && (
              <p className="mt-4 rounded-lg bg-green-500/10 p-3 text-sm text-green-300">
                {cartMessage}
              </p>
            )}
            {cartError && (
              <p className="mt-4 rounded-lg bg-red-500/10 p-3 text-sm text-red-300">
                {cartError}
              </p>
            )}
          </div>
        </div>
      )}

      {showAuth && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
          onClick={() => setShowAuth(false)}
        >
          <div
            className="w-full max-w-md rounded-2xl border border-purple-500/30 bg-[#171322] p-7 shadow-2xl"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="mb-6 flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-purple-400">
                  WELCOME TO TWIGGY GENIE
                </p>
                <h2 className="mt-2 text-2xl font-bold">
                  {authMode === "login" ? "Welcome back!" : "Create account"}
                </h2>
                <p className="mt-1 text-sm text-gray-400">
                  {authMode === "login"
                    ? "Login to continue your food journey."
                    : "Join us and discover delicious food."}
                </p>
              </div>

              <button
                onClick={() => setShowAuth(false)}
                className="rounded-lg px-3 py-2 text-gray-400 hover:bg-white/10"
              >
                ✕
              </button>
            </div>

            <div className="mb-6 grid grid-cols-2 rounded-xl bg-white/5 p-1">
              <button
                type="button"
                onClick={() => {
                  setAuthMode("login");
                  setAuthError("");
                }}
                className={`rounded-lg py-2 text-sm font-semibold ${
                  authMode === "login"
                    ? "bg-purple-600 text-white"
                    : "text-gray-400"
                }`}
              >
                Login
              </button>

              <button
                type="button"
                onClick={() => {
                  setAuthMode("register");
                  setAuthError("");
                }}
                className={`rounded-lg py-2 text-sm font-semibold ${
                  authMode === "register"
                    ? "bg-purple-600 text-white"
                    : "text-gray-400"
                }`}
              >
                Register
              </button>
            </div>

            <form onSubmit={handleAuth} className="space-y-4">
              {authMode === "register" && (
                <>
                  <input
                    type="text"
                    placeholder="Full name"
                    required
                    value={authForm.name}
                    onChange={(e) =>
                      setAuthForm({ ...authForm, name: e.target.value })
                    }
                    className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none focus:border-purple-500"
                  />

                  <input
                    type="text"
                    placeholder="City"
                    required
                    value={authForm.city}
                    onChange={(e) =>
                      setAuthForm({ ...authForm, city: e.target.value })
                    }
                    className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none focus:border-purple-500"
                  />

                  <input
                    type="text"
                    placeholder="Delivery address"
                    required
                    value={authForm.address}
                    onChange={(e) =>
                      setAuthForm({ ...authForm, address: e.target.value })
                    }
                    className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none focus:border-purple-500"
                  />
                </>
              )}

              <input
                type="email"
                placeholder="Email address"
                required
                value={authForm.email}
                onChange={(e) =>
                  setAuthForm({ ...authForm, email: e.target.value })
                }
                className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none focus:border-purple-500"
              />

              <input
                type="password"
                placeholder="Password"
                required
                minLength={6}
                value={authForm.password}
                onChange={(e) =>
                  setAuthForm({ ...authForm, password: e.target.value })
                }
                className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white outline-none focus:border-purple-500"
              />

              {authError && (
                <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-300">
                  {authError}
                </p>
              )}

              <button
                type="submit"
                disabled={authLoading}
                className="w-full rounded-xl bg-purple-600 py-3 font-semibold transition hover:bg-purple-700 disabled:opacity-50"
              >
                {authLoading
                  ? "Please wait..."
                  : authMode === "login"
                    ? "Login"
                    : "Create account"}
              </button>
            </form>
          </div>
        </div>
      )}
      <section className="mx-auto mt-20 mb-16 max-w-4xl rounded-3xl border border-purple-500/30 bg-[#171322] p-6 md:p-8">
        <div className="mb-6 text-center">
          <p className="text-sm font-semibold tracking-widest text-purple-400">
            YOUR AI FOOD COMPANION
          </p>
          <h2 className="mt-2 text-3xl font-bold text-white">
            Meet Twiggy Genie AI 🍽️
          </h2>
          <p className="mt-2 text-gray-400">
            Tell me what you're craving. I'll help you find it!
          </p>
        </div>

        <div className="mb-5 max-h-96 space-y-4 overflow-y-auto rounded-xl bg-black/20 p-4">
          {chatMessages.map((msg, index) => (
            <div
              key={index}
              className={`flex ${
                msg.role === "user" ? "justify-end" : "justify-start"
              }`}
            >
              <div
                className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 ${
                  msg.role === "user"
                    ? "bg-purple-600 text-white"
                    : "border border-white/10 bg-[#241b32] text-gray-200"
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))}

          {chatLoading && (
            <p className="text-sm text-purple-300">Twiggy is thinking...</p>
          )}
        </div>

        {chatError && <p className="mb-3 text-sm text-red-400">{chatError}</p>}

        <form
          onSubmit={(event) => {
            event.preventDefault();
            sendChatMessage();
          }}
          className="flex gap-3"
        >
          <input
            value={chatInput}
            onChange={(event) => setChatInput(event.target.value)}
            placeholder="Ask Twiggy anything about food..."
            className="min-w-0 flex-1 rounded-xl border border-white/10 bg-black/30 px-4 py-3 text-white outline-none focus:border-purple-500"
            disabled={chatLoading}
          />

          <button
            type="submit"
            disabled={chatLoading || !chatInput.trim()}
            className="rounded-xl bg-purple-600 px-6 py-3 font-semibold text-white transition hover:bg-purple-700 disabled:opacity-50"
          >
            Send
          </button>
        </form>
      </section>

      <footer className="border-t border-white/10 px-6 py-8 text-center text-sm text-gray-500">
        © 2026 Twiggy Genie. Made with ❤️
      </footer>
    </div>
  );
}
