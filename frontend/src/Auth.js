import React, { useState } from "react";
import { FaDna, FaEnvelope, FaLock, FaUser } from "react-icons/fa";
import API from "./api";
import InstallApp from "./InstallApp";
import "./Auth.css";

function Auth({ onLogin }) {
  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage("");
    setSuccess(false);

    try {
      if (isLogin) {
        const response = await API.post("/login", {
          email,
          password,
        });

        localStorage.setItem("token", response.data.token);
        onLogin(response.data.user);
      } else {
        await API.post("/register", {
          name,
          email,
          password,
        });

        setSuccess(true);
        setMessage("Registration successful! Please sign in.");
        setIsLogin(true);
        setPassword("");
      }
    } catch (error) {
      setMessage(
        error.response?.data?.message ||
        "Unable to connect. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-intro">
        <FaDna className="auth-dna" />
        <h1>GeneScope</h1>
        <h2>Decode. Discover. Transform.</h2>
        <p>
          Your intelligent platform for genomic sequence
          analysis and biological insights.
        </p>

        <div className="auth-features">
          <span>✓ FASTQ Sequence Analysis</span>
          <span>✓ Genomic Quality Assessment</span>
          <span>✓ Personalized Analysis Dashboard</span>
          <span>✓ Analysis History and Reports</span>
        </div>
      </div>

      <div className="auth-card">
        <div className="auth-brand">
          <FaDna /> GeneScope Pipeline
        </div>

        <h2>{isLogin ? "Welcome back!" : "Create account"}</h2>

        <p>
          {isLogin
            ? "Sign in to your genomic workspace."
            : "Start your genomic exploration today."}
        </p>

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <div className="auth-field">
              <FaUser />
              <input
                type="text"
                placeholder="Full name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                maxLength={100}
                required
              />
            </div>
          )}

          <div className="auth-field">
            <FaEnvelope />
            <input
              type="email"
              placeholder="Email address"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="auth-field">
            <FaLock />
            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={8}
              maxLength={128}
              required
            />
          </div>

          {message && (
            <div className={success ? "auth-success" : "auth-error"}>
              {message}
            </div>
          )}

          <button
            className="auth-submit"
            type="submit"
            disabled={loading}
          >
            {loading
              ? "Please wait..."
              : isLogin
              ? "Sign In"
              : "Create Account"}
          </button>
        </form>

        <div className="auth-switch">
          {isLogin
            ? "Don't have an account?"
            : "Already have an account?"}

          <button
            type="button"
            disabled={loading}
            onClick={() => {
              setIsLogin(!isLogin);
              setMessage("");
              setPassword("");
            }}
          >
            {isLogin ? "Register" : "Sign In"}
          </button>
        </div>

        <InstallApp />

        <div className="auth-footer">
          GeneScope Pipeline 2.0 | Genomic Intelligence
        </div>
      </div>
    </div>
  );
}

export default Auth;