import React, { useState, useEffect } from "react";
import { Shield, ChevronLeft, Eye, EyeOff, Building2, ShoppingCart, Activity, IndianRupee, FileBarChart, Mail, KeyRound, Globe } from "lucide-react";
import { Role } from "../data";
import { signInWithGoogleOAuth, getStoredGoogleClientId, saveGoogleClientId } from "../services/googleAuth";

interface RoleSelectProps {
  onLoginSuccess: (role: Role, userEmail: string, userName: string) => void;
}

export function RoleSelect({ onLoginSuccess }: RoleSelectProps) {
  const [currentView, setCurrentView] = useState<"role-select" | "login" | "register" | "forgot" | "reset" | "google-picker">("role-select");
  const [selectedRole, setSelectedRole] = useState<Role>("Administrator");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [employeeId, setEmployeeId] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [mobileNumber, setMobileNumber] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [successMsg, setSuccessMsg] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Password reset state (token is never displayed in the UI)
  const [resetToken, setResetToken] = useState("");
  const [resetEmailSent, setResetEmailSent] = useState(false);

  // If the user opened a password reset link from their email, read the token silently
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const tokenFromUrl = params.get("reset_token") || params.get("token");
    if (tokenFromUrl) {
      setResetToken(tokenFromUrl);
      setCurrentView("reset");
      params.delete("reset_token");
      params.delete("token");
      const newQuery = params.toString();
      const cleanUrl = window.location.pathname + (newQuery ? `?${newQuery}` : "") + window.location.hash;
      window.history.replaceState({}, document.title, cleanUrl);
    }
  }, []);

  // Direct Google OAuth 2.0 Client ID state
  const [googleClientId, setGoogleClientId] = useState(getStoredGoogleClientId() || "");

  const roles: { role: Role; desc: string; icon: React.ElementType; color: string; bg: string }[] = [
    { role: "Administrator",        desc: "Platform & system control",   icon: Shield,       color: "#1565C0", bg: "#EEF4FF" },
    { role: "Procurement Manager",  desc: "Vendors & purchase orders",   icon: ShoppingCart, color: "#2E7D32", bg: "#E8F5E9" },
    { role: "Supply Chain Manager", desc: "Logistics & fulfillment",     icon: Activity,     color: "#6A1B9A", bg: "#F3E5F5" },
    { role: "Finance Officer",      desc: "Budgets & payments",          icon: IndianRupee,  color: "#E65100", bg: "#FFF3E0" },
    { role: "Vendor",               desc: "Supplier portal access",      icon: Building2,    color: "#006064", bg: "#E0F7FA" },
    { role: "Auditor",              desc: "Compliance & reporting",      icon: FileBarChart, color: "#B71C1C", bg: "#FFEBEE" },
  ];

  const handleRoleSelect = (r: Role) => {
    setSelectedRole(r);
    setErrorMsg("");
    setSuccessMsg("");
    setEmail("");
    setPassword("");
    setCurrentView("login");
  };

  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !email.includes("@")) {
      setErrorMsg("Please enter a valid email address.");
      return;
    }
    if (!password.trim()) {
      setErrorMsg("Password is required.");
      return;
    }
    setErrorMsg("");
    setIsSubmitting(true);

    try {
      const res = await fetch("/api/v1/auth/login/json", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: email.trim(),
          password: password.trim(),
          role: selectedRole
        })
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || `Access Denied: Account '${email}' is not registered. Please register first or sign in with Google.`);
        setIsSubmitting(false);
        return;
      }
      localStorage.setItem("token", data.access_token);
      onLoginSuccess(selectedRole, data.user.email, data.user.full_name);
    } catch (err) {
      setErrorMsg("Unable to reach authentication server. Please ensure the backend is running.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRegisterSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fullName.trim() || !email.trim() || !mobileNumber.trim() || !password.trim()) {
      setErrorMsg("All fields are mandatory.");
      return;
    }
    if (!email.includes("@")) {
      setErrorMsg("Invalid email format.");
      return;
    }
    if (selectedRole === "Vendor" && !companyName.trim()) {
      setErrorMsg("Company Name is required for Vendors.");
      return;
    }
    if (selectedRole !== "Vendor" && !employeeId.trim()) {
      setErrorMsg("Employee ID is required for internal users.");
      return;
    }
    if (password !== confirmPassword) {
      setErrorMsg("Passwords do not match.");
      return;
    }
    if (password.length < 6) {
      setErrorMsg("Password must be at least 6 characters.");
      return;
    }
    setErrorMsg("");
    setIsSubmitting(true);

    try {
      const res = await fetch("/api/v1/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: email.trim(),
          password: password.trim(),
          full_name: fullName.trim(),
          mobile_number: mobileNumber.trim(),
          employee_id: selectedRole === "Vendor" ? null : employeeId.trim(),
          company_name: selectedRole === "Vendor" ? companyName.trim() : null,
          role: selectedRole
        })
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || "Registration failed. Please check details.");
        setIsSubmitting(false);
        return;
      }
      setSuccessMsg("Registration successful! Account is now registered in the database. Please log in.");
      setPassword("");
      setConfirmPassword("");
      setCurrentView("login");
    } catch (err) {
      setErrorMsg("Registration server error. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  /** Send verified Google OAuth token to backend for server-side verification */
  const handleBackendGoogleAuth = async (accessToken: string, clientId: string) => {
    setErrorMsg("");
    setSuccessMsg("");
    setIsSubmitting(true);
    try {
      const res = await fetch("/api/v1/auth/google-login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          access_token: accessToken,
          client_id: clientId,
          role: selectedRole
        })
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || "Google authentication failed.");
        setIsSubmitting(false);
        return;
      }
      localStorage.setItem("token", data.access_token);
      onLoginSuccess(selectedRole, data.user.email, data.user.full_name);
    } catch (err) {
      setErrorMsg("Server error during Google authentication.");
    } finally {
      setIsSubmitting(false);
    }
  };

  /** Primary Google Click Handler — Launches direct Google OAuth 2.0 popup */
  const handleInitiateGoogleAuth = async () => {
    setErrorMsg("");
    setSuccessMsg("");
    setIsSubmitting(true);

    const clientId = getStoredGoogleClientId();
    if (clientId) {
      try {
        const result = await signInWithGoogleOAuth();
        await handleBackendGoogleAuth(result.accessToken, result.clientId);
        return;
      } catch (err: any) {
        if (err.message === "POPUP_CLOSED") {
          setErrorMsg("Google Sign-In popup was closed before completion.");
          setIsSubmitting(false);
          return;
        }
        if (err.message === "GOOGLE_SCRIPT_LOAD_FAILED") {
          setErrorMsg("Could not load Google Sign-In script. Please check your internet connection.");
          setIsSubmitting(false);
          return;
        }
        if (err.message !== "GOOGLE_OAUTH_NOT_CONFIGURED") {
          setErrorMsg(err.message || "Failed to authenticate with Google OAuth.");
          setIsSubmitting(false);
          return;
        }
      }
    }

    // If Google OAuth Client ID is not yet configured, open setup view
    setIsSubmitting(false);
    setCurrentView("google-picker");
  };

  /** Save Google OAuth 2.0 Client ID and immediately launch Google popup */
  const handleSaveGoogleClientIdAndLogin = async () => {
    const trimmed = googleClientId.trim();
    if (!trimmed || !trimmed.includes(".apps.googleusercontent.com")) {
      setErrorMsg("Please enter a valid Google OAuth 2.0 Web Client ID (ending in .apps.googleusercontent.com).");
      return;
    }
    saveGoogleClientId(trimmed);
    setSuccessMsg("Google OAuth Client ID saved! Opening Google Sign-In...");
    setErrorMsg("");
    setIsSubmitting(true);

    try {
      const result = await signInWithGoogleOAuth();
      await handleBackendGoogleAuth(result.accessToken, result.clientId);
    } catch (err: any) {
      if (err.message === "POPUP_CLOSED") {
        setErrorMsg("Google Sign-In popup was closed before completion.");
      } else {
        setErrorMsg(err.message || "Google OAuth authentication failed. Check your Client ID and Authorized JavaScript Origins.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleForgotSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !email.includes("@")) {
      setErrorMsg("Please enter a valid registered email.");
      return;
    }
    setErrorMsg("");
    setIsSubmitting(true);

    try {
      const res = await fetch("/api/v1/auth/forgot-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email.trim() })
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || `No registered account found with email '${email}'.`);
        setIsSubmitting(false);
        return;
      }
      setResetEmailSent(true);
      setSuccessMsg(data.message || `Password reset link dispatched to ${email}!`);
    } catch (err) {
      setErrorMsg("Failed to dispatch reset email.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleResetSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!resetToken) {
      setErrorMsg("Reset link is missing or expired. Please request a new password reset email.");
      return;
    }
    if (password.length < 6) {
      setErrorMsg("Password must be at least 6 characters.");
      return;
    }
    if (password !== confirmPassword) {
      setErrorMsg("Passwords do not match.");
      return;
    }
    setErrorMsg("");
    setIsSubmitting(true);

    try {
      const res = await fetch("/api/v1/auth/reset-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          token: resetToken,
          new_password: password
        })
      });
      const data = await res.json();
      if (!res.ok) {
        setErrorMsg(data.detail || "Invalid or expired reset token.");
        setIsSubmitting(false);
        return;
      }
      setSuccessMsg("Password updated successfully! Redirecting to login...");
      setResetToken("");
      setPassword("");
      setConfirmPassword("");
      setTimeout(() => {
        setCurrentView("login");
      }, 1500);
    } catch (err) {
      setErrorMsg("Failed to update password.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f0f4f8", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: 24, fontFamily: "Inter, sans-serif" }}>
      <div style={{ width: "100%", maxWidth: currentView === "role-select" ? 700 : 460, background: "#fff", borderRadius: 20, border: "1px solid #E4E7EC", padding: "40px", boxShadow: "0 10px 25px -5px rgba(0,0,0,0.05)" }}>
        
        {/* LOGO */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 10, marginBottom: 4 }}>
          <div style={{ width: 38, height: 38, background: "#1565C0", borderRadius: 10, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Shield size={20} color="#fff" />
          </div>
          <span style={{ fontSize: 24, fontWeight: 800, color: "#111827" }}>VendorIQ</span>
        </div>
        <div style={{ fontSize: 10, color: "#667085", letterSpacing: "0.12em", fontWeight: 600, textAlign: "center", marginBottom: currentView === "role-select" ? 36 : 24 }}>
          ENTERPRISE PROCUREMENT INTELLIGENCE
        </div>

        {errorMsg && (
          <div style={{ background: "#FFEBEE", border: "1px solid #C6282830", borderRadius: 8, padding: "10px 14px", fontSize: 13, color: "#C62828", marginBottom: 20 }}>
            {errorMsg}
          </div>
        )}
        {successMsg && (
          <div style={{ background: "#E8F5E9", border: "1px solid #2E7D3230", borderRadius: 8, padding: "10px 14px", fontSize: 13, color: "#2E7D32", marginBottom: 20 }}>
            {successMsg}
          </div>
        )}

        {/* 1. ROLE SELECT VIEW */}
        {currentView === "role-select" && (
          <div>
            <h2 style={{ fontSize: 20, fontWeight: 700, color: "#111827", textAlign: "center", marginBottom: 6 }}>Who are you signing in as?</h2>
            <p style={{ fontSize: 13, color: "#667085", textAlign: "center", marginBottom: 32 }}>Select your department or portal role to proceed</p>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14, marginBottom: 24 }}>
              {roles.map(({ role, desc, icon: Icon, color, bg }) => (
                <button
                  key={role}
                  onClick={() => handleRoleSelect(role)}
                  style={{ display: "flex", alignItems: "center", gap: 14, padding: "16px 20px", border: "1px solid #E4E7EC", borderRadius: 14, background: "#fff", cursor: "pointer", textAlign: "left", transition: "border-color 0.15s, box-shadow 0.15s", fontFamily: "Inter, sans-serif" }}
                  onMouseEnter={e => { e.currentTarget.style.borderColor = color; e.currentTarget.style.boxShadow = `0 0 0 3px ${color}14`; }}
                  onMouseLeave={e => { e.currentTarget.style.borderColor = "#E4E7EC"; e.currentTarget.style.boxShadow = "none"; }}
                >
                  <div style={{ width: 44, height: 44, borderRadius: 12, background: bg, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>
                    <Icon size={20} color={color} />
                  </div>
                  <div>
                    <div style={{ fontSize: 14, fontWeight: 700, color: "#111827" }}>{role}</div>
                    <div style={{ fontSize: 11, color: "#667085", marginTop: 2 }}>{desc}</div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* 2. LOGIN VIEW */}
        {currentView === "login" && (
          <form onSubmit={handleLoginSubmit}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, background: "#EEF4FF", padding: "6px 12px", borderRadius: 999, fontSize: 12, fontWeight: 600, color: "#1565C0" }}>
                <Shield size={12} /> {selectedRole}
              </div>
              <button type="button" onClick={() => setCurrentView("role-select")} style={{ background: "none", border: "none", cursor: "pointer", fontSize: 12, color: "#667085", display: "flex", alignItems: "center", gap: 4, fontFamily: "Inter, sans-serif" }}>
                <ChevronLeft size={14} /> Change role
              </button>
            </div>

            <h3 style={{ fontSize: 20, fontWeight: 800, color: "#111827", marginBottom: 4 }}>Welcome back</h3>
            <p style={{ fontSize: 13, color: "#667085", marginBottom: 20 }}>Sign in using your registered {selectedRole.toLowerCase()} credentials</p>

            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase" }}>Email Address</label>
                <input
                  type="email" value={email} onChange={e => setEmail(e.target.value)} required
                  placeholder="name@company.com"
                  style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }}
                />
              </div>

              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase" }}>Password</label>
                <div style={{ position: "relative" }}>
                  <input
                    type={showPassword ? "text" : "password"} value={password} onChange={e => setPassword(e.target.value)} required
                    placeholder="••••••••"
                    style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", paddingRight: "40px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }}
                  />
                  <button type="button" onClick={() => setShowPassword(!showPassword)} style={{ position: "absolute", right: 12, top: "50%", transform: "translateY(-50%)", background: "none", border: "none", cursor: "pointer", color: "#667085" }}>
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>

              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 13 }}>
                <label style={{ display: "flex", alignItems: "center", gap: 6, color: "#374151", cursor: "pointer" }}>
                  <input type="checkbox" defaultChecked /> Remember me
                </label>
                <button type="button" onClick={() => { setErrorMsg(""); setSuccessMsg(""); setResetEmailSent(false); setCurrentView("forgot"); }} style={{ background: "none", border: "none", color: "#1565C0", fontWeight: 600, cursor: "pointer" }}>
                  Forgot password?
                </button>
              </div>

              <button type="submit" disabled={isSubmitting} style={{ width: "100%", padding: "12px", background: "#1565C0", color: "#fff", borderRadius: 8, border: "none", fontSize: 14, fontWeight: 700, cursor: isSubmitting ? "not-allowed" : "pointer", fontFamily: "Inter, sans-serif", marginTop: 4, opacity: isSubmitting ? 0.7 : 1 }}>
                {isSubmitting ? "Verifying..." : "Sign In"}
              </button>

              <div style={{ display: "flex", alignItems: "center", gap: 10, margin: "4px 0" }}>
                <div style={{ flex: 1, height: 1, background: "#E4E7EC" }} />
                <span style={{ fontSize: 11, color: "#9CA3AF", textTransform: "uppercase", fontWeight: 600 }}>Or continue with</span>
                <div style={{ flex: 1, height: 1, background: "#E4E7EC" }} />
              </div>

              {/* Direct Google OAuth 2.0 Sign-in Button */}
              <button
                type="button"
                onClick={handleInitiateGoogleAuth}
                disabled={isSubmitting}
                style={{
                  width: "100%",
                  padding: "10px 14px",
                  background: "#fff",
                  color: "#374151",
                  borderRadius: 8,
                  border: "1px solid #E4E7EC",
                  fontSize: 13,
                  fontWeight: 600,
                  cursor: isSubmitting ? "not-allowed" : "pointer",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 10,
                  fontFamily: "Inter, sans-serif"
                }}
              >
                <svg width="18" height="18" viewBox="0 0 24 24">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                </svg>
                Continue with Google
              </button>
            </div>

            <div style={{ borderTop: "1px solid #E4E7EC", marginTop: 24, paddingTop: 18, textAlign: "center" }}>
              <p style={{ fontSize: 13, color: "#667085" }}>
                New to the platform?{" "}
                <button type="button" onClick={() => { setErrorMsg(""); setSuccessMsg(""); setCurrentView("register"); }} style={{ background: "none", border: "none", color: "#1565C0", fontWeight: 700, cursor: "pointer" }}>
                  Create account
                </button>
              </p>
            </div>
          </form>
        )}

        {/* 3. REGISTER VIEW */}
        {currentView === "register" && (
          <form onSubmit={handleRegisterSubmit}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, background: "#EEF4FF", padding: "6px 12px", borderRadius: 999, fontSize: 12, fontWeight: 600, color: "#1565C0" }}>
                <Shield size={12} /> {selectedRole}
              </div>
              <button type="button" onClick={() => { setErrorMsg(""); setSuccessMsg(""); setCurrentView("login"); }} style={{ background: "none", border: "none", cursor: "pointer", fontSize: 12, color: "#1565C0", fontWeight: 700, display: "flex", alignItems: "center", gap: 4, fontFamily: "Inter, sans-serif" }}>
                <ChevronLeft size={14} /> Back to Login
              </button>
            </div>

            <h3 style={{ fontSize: 20, fontWeight: 800, color: "#111827", marginBottom: 4 }}>Register Account</h3>
            <p style={{ fontSize: 13, color: "#667085", marginBottom: 20 }}>Apply for a registered portal profile under {selectedRole}</p>

            <button
              type="button"
              onClick={handleInitiateGoogleAuth}
              disabled={isSubmitting}
              style={{
                width: "100%",
                padding: "10px 14px",
                background: "#fff",
                color: "#374151",
                borderRadius: 8,
                border: "1px solid #E4E7EC",
                fontSize: 13,
                fontWeight: 600,
                cursor: isSubmitting ? "not-allowed" : "pointer",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 10,
                fontFamily: "Inter, sans-serif",
                marginBottom: 16
              }}
            >
              <svg width="18" height="18" viewBox="0 0 24 24">
                <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
              </svg>
              Fast Sign Up with Google
            </button>

            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 16 }}>
              <div style={{ flex: 1, height: 1, background: "#E4E7EC" }} />
              <span style={{ fontSize: 11, color: "#9CA3AF", textTransform: "uppercase", fontWeight: 600 }}>Or register manually</span>
              <div style={{ flex: 1, height: 1, background: "#E4E7EC" }} />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Full Name</label>
                <input type="text" value={fullName} onChange={e => setFullName(e.target.value)} required placeholder="John Doe" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>

              {selectedRole === "Vendor" ? (
                <div>
                  <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Company Name</label>
                  <input type="text" value={companyName} onChange={e => setCompanyName(e.target.value)} required placeholder="Acmecorp Ltd" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
                </div>
              ) : (
                <div>
                  <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Employee ID</label>
                  <input type="text" value={employeeId} onChange={e => setEmployeeId(e.target.value)} required placeholder="EMP-2026-92" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
                </div>
              )}

              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Email Address</label>
                <input type="email" value={email} onChange={e => setEmail(e.target.value)} required placeholder="name@company.com" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>

              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Mobile Number</label>
                <input type="tel" value={mobileNumber} onChange={e => setMobileNumber(e.target.value)} required placeholder="+91 99999 88888" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <div>
                  <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Password</label>
                  <input type="password" value={password} onChange={e => setPassword(e.target.value)} required placeholder="Min 6 chars" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
                </div>
                <div>
                  <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Confirm</label>
                  <input type="password" value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)} required placeholder="Retype pass" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
                </div>
              </div>

              <button type="submit" disabled={isSubmitting} style={{ width: "100%", padding: "12px", background: "#1565C0", color: "#fff", borderRadius: 8, border: "none", fontSize: 14, fontWeight: 700, cursor: isSubmitting ? "not-allowed" : "pointer", fontFamily: "Inter, sans-serif", marginTop: 8, opacity: isSubmitting ? 0.7 : 1 }}>
                {isSubmitting ? "Registering..." : "Register Account"}
              </button>
            </div>
          </form>
        )}

        {/* 4. DIRECT GOOGLE OAUTH 2.0 SETUP VIEW (GOOGLE IDENTITY SERVICES) */}
        {currentView === "google-picker" && (
          <div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, background: "#EEF4FF", padding: "6px 12px", borderRadius: 999, fontSize: 12, fontWeight: 600, color: "#1565C0" }}>
                <Shield size={12} /> {selectedRole}
              </div>
              <button type="button" onClick={() => setCurrentView("login")} style={{ background: "none", border: "none", cursor: "pointer", fontSize: 12, color: "#1565C0", fontWeight: 700, display: "flex", alignItems: "center", gap: 4, fontFamily: "Inter, sans-serif" }}>
                <ChevronLeft size={14} /> Back
              </button>
            </div>

            <div style={{ textAlign: "center", marginBottom: 20 }}>
              <div style={{ display: "inline-flex", padding: 10, background: "#F8FAFC", borderRadius: "50%", marginBottom: 10 }}>
                <svg width="32" height="32" viewBox="0 0 24 24">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                </svg>
              </div>
              <h3 style={{ fontSize: 18, fontWeight: 800, color: "#111827", marginBottom: 4 }}>Direct Google OAuth 2.0</h3>
              <p style={{ fontSize: 13, color: "#667085" }}>Sign in directly with Google (no Firebase) as <strong>{selectedRole}</strong></p>
            </div>

            <div style={{ background: "#EEF4FF50", border: "1px solid #1565C030", borderRadius: 12, padding: 18 }}>
              <div style={{ fontSize: 13, fontWeight: 700, color: "#1565C0", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
                <Globe size={15} /> Google OAuth Client ID Setup
              </div>
              <div style={{ fontSize: 12, color: "#475569", marginBottom: 12, lineHeight: 1.5 }}>
                Paste your <strong>OAuth 2.0 Web Client ID</strong> from Google Cloud Console (with <code>http://localhost:5173</code> in Authorized JavaScript Origins). Tokens are verified server-side by VendorIQ.
              </div>
              <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#475569", marginBottom: 4, textTransform: "uppercase" }}>
                VITE_GOOGLE_CLIENT_ID
              </label>
              <input
                type="text"
                placeholder="1234567890-abcdefg.apps.googleusercontent.com"
                value={googleClientId}
                onChange={e => setGoogleClientId(e.target.value)}
                style={{ width: "100%", boxSizing: "border-box", padding: "9px 12px", borderRadius: 8, border: "1px solid #CBD5E1", fontSize: 12, marginBottom: 12, outline: "none", fontFamily: "monospace", background: "#fff" }}
              />
              <button
                type="button"
                disabled={isSubmitting || !googleClientId.trim()}
                onClick={handleSaveGoogleClientIdAndLogin}
                style={{ width: "100%", padding: "11px", background: "#1565C0", color: "#fff", borderRadius: 8, border: "none", fontSize: 13, fontWeight: 700, cursor: (isSubmitting || !googleClientId.trim()) ? "not-allowed" : "pointer", display: "flex", alignItems: "center", justifyContent: "center", gap: 8, fontFamily: "Inter, sans-serif", opacity: (isSubmitting || !googleClientId.trim()) ? 0.6 : 1 }}
              >
                <KeyRound size={15} />
                {isSubmitting ? "Opening Google..." : "Save Client ID & Sign In with Google"}
              </button>
              <div style={{ fontSize: 11, color: "#64748B", marginTop: 10, textAlign: "center" }}>
                For permanent setup, set <code>VITE_GOOGLE_CLIENT_ID</code> in <code>frontend/.env</code>.
              </div>
            </div>
          </div>
        )}

        {/* 5. FORGOT PASSWORD VIEW (Connected to Gmail) */}
        {currentView === "forgot" && (
          <form onSubmit={handleForgotSubmit}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, background: "#EEF4FF", padding: "6px 12px", borderRadius: 999, fontSize: 12, fontWeight: 600, color: "#1565C0" }}>
                <Shield size={12} /> {selectedRole}
              </div>
              <button type="button" onClick={() => { setErrorMsg(""); setSuccessMsg(""); setCurrentView("login"); }} style={{ background: "none", border: "none", cursor: "pointer", fontSize: 12, color: "#1565C0", fontWeight: 700, display: "flex", alignItems: "center", gap: 4, fontFamily: "Inter, sans-serif" }}>
                <ChevronLeft size={14} /> Back to Login
              </button>
            </div>
            <h3 style={{ fontSize: 20, fontWeight: 800, color: "#111827", marginBottom: 4 }}>Forgot Password?</h3>
            <p style={{ fontSize: 13, color: "#667085", marginBottom: 20 }}>Enter your registered email address. A recovery reset link will be dispatched to your Gmail inbox.</p>

            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Registered Email</label>
                <input type="email" value={email} onChange={e => setEmail(e.target.value)} required placeholder="name@company.com" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>
              <button type="submit" disabled={isSubmitting} style={{ width: "100%", padding: "12px", background: "#1565C0", color: "#fff", borderRadius: 8, border: "none", fontSize: 14, fontWeight: 700, cursor: isSubmitting ? "not-allowed" : "pointer", fontFamily: "Inter, sans-serif" }}>
                {isSubmitting ? "Connecting to Gmail..." : "Send Reset Link to Gmail"}
              </button>

              {/* Email Dispatch Confirmation (no token exposed) */}
              {resetEmailSent && (
                <div style={{ background: "#F0FDF4", border: "1px solid #86EFAC", borderRadius: 8, padding: 14, marginTop: 8 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 6, color: "#166534", fontSize: 13, fontWeight: 700, marginBottom: 4 }}>
                    <Mail size={16} /> Password Reset Email Sent
                  </div>
                  <div style={{ fontSize: 12, color: "#15803D" }}>
                    Please check your inbox for <strong>{email}</strong> and open the reset link sent to your email to create a new password.
                  </div>
                </div>
              )}
            </div>
          </form>
        )}

        {/* 6. RESET PASSWORD VIEW */}
        {currentView === "reset" && (
          <form onSubmit={handleResetSubmit}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 6, background: "#EEF4FF", padding: "6px 12px", borderRadius: 999, fontSize: 12, fontWeight: 600, color: "#1565C0" }}>
                <Shield size={12} /> {selectedRole}
              </div>
              <button type="button" onClick={() => { setErrorMsg(""); setSuccessMsg(""); setCurrentView("login"); }} style={{ background: "none", border: "none", cursor: "pointer", fontSize: 12, color: "#1565C0", fontWeight: 700, display: "flex", alignItems: "center", gap: 4, fontFamily: "Inter, sans-serif" }}>
                <ChevronLeft size={14} /> Back to Login
              </button>
            </div>
            <h3 style={{ fontSize: 20, fontWeight: 800, color: "#111827", marginBottom: 4 }}>Create New Password</h3>
            <p style={{ fontSize: 13, color: "#667085", marginBottom: 20 }}>Set a strong password for your registered account</p>

            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>New Password</label>
                <input type="password" value={password} onChange={e => setPassword(e.target.value)} required placeholder="Min 6 characters" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>
              <div>
                <label style={{ display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: "0.05em" }}>Confirm Password</label>
                <input type="password" value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)} required placeholder="Confirm password" style={{ width: "100%", boxSizing: "border-box", padding: "10px 14px", borderRadius: 8, border: "1px solid #E4E7EC", fontSize: 14, outline: "none", fontFamily: "Inter, sans-serif" }} />
              </div>
              <button type="submit" disabled={isSubmitting} style={{ width: "100%", padding: "12px", background: "#1565C0", color: "#fff", borderRadius: 8, border: "none", fontSize: 14, fontWeight: 700, cursor: isSubmitting ? "not-allowed" : "pointer", fontFamily: "Inter, sans-serif", marginTop: 4 }}>
                {isSubmitting ? "Saving..." : "Save Password & Update Account"}
              </button>
            </div>
          </form>
        )}

      </div>
      <p style={{ marginTop: 20, fontSize: 12, color: "#9CA3AF" }}>© 2026 VendorIQ · Enterprise Procurement Platform</p>
    </div>
  );
}
