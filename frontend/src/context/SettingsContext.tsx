import React, { createContext, useContext, useState, useEffect } from "react";

export interface SystemSettings {
  orgName: string;
  gstOrgNum: string;
  panOrg: string;
  currency: string;
  timezone: string;
  fiscalYear: string;
  language: string;
  dateFormat: string;
}

const DEFAULT_SETTINGS: SystemSettings = {
  orgName: "VendorIQ Enterprise Pvt Ltd",
  gstOrgNum: "27AAAAA1111A1Z1",
  panOrg: "AAAAA1111A",
  currency: "INR (₹)",
  timezone: "Asia/Kolkata (IST)",
  fiscalYear: "April – March",
  language: "English",
  dateFormat: "DD/MM/YYYY"
};

interface SettingsContextType {
  settings: SystemSettings;
  updateSettings: (newSettings: Partial<SystemSettings>) => Promise<void>;
  resetSettings: () => void;
  formatCurrency: (amount: number, compact?: boolean) => string;
  formatDate: (dateInput: string | Date | undefined | null) => string;
}

const SettingsContext = createContext<SettingsContextType | null>(null);

export function SettingsProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettings] = useState<SystemSettings>(() => {
    try {
      const saved = localStorage.getItem("vendor_iq_settings");
      if (saved) return { ...DEFAULT_SETTINGS, ...JSON.parse(saved) };
    } catch (e) {}
    return DEFAULT_SETTINGS;
  });

  // Sync settings with backend on mount
  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/v1/settings/")
      .then(res => res.json())
      .then(data => {
        if (data && data.org_name) {
          setSettings(prev => ({
            ...prev,
            orgName: data.org_name || prev.orgName,
            gstOrgNum: data.gst_org_num || prev.gstOrgNum,
            panOrg: data.pan_org || prev.panOrg,
            currency: data.currency || prev.currency,
            timezone: data.timezone || prev.timezone,
            fiscalYear: data.fiscal_year || prev.fiscalYear,
            language: data.language || prev.language,
            dateFormat: data.date_format || prev.dateFormat
          }));
        }
      })
      .catch(() => {});
  }, []);

  const updateSettings = async (newSettings: Partial<SystemSettings>) => {
    const updated = { ...settings, ...newSettings };
    setSettings(updated);
    try {
      localStorage.setItem("vendor_iq_settings", JSON.stringify(updated));
      await fetch("http://127.0.0.1:8000/api/v1/settings/", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          org_name: updated.orgName,
          gst_org_num: updated.gstOrgNum,
          pan_org: updated.panOrg,
          currency: updated.currency,
          timezone: updated.timezone,
          fiscal_year: updated.fiscalYear,
          language: updated.language,
          date_format: updated.dateFormat
        })
      });
    } catch (e) {}
  };

  const resetSettings = () => {
    setSettings(DEFAULT_SETTINGS);
    try {
      localStorage.setItem("vendor_iq_settings", JSON.stringify(DEFAULT_SETTINGS));
    } catch (e) {}
  };

  const formatCurrency = (amount: number, compact: boolean = false): string => {
    const num = isNaN(amount) ? 0 : amount;
    const curr = settings.currency || "INR (₹)";

    if (curr.includes("USD") || curr.includes("$")) {
      if (compact) {
        if (Math.abs(num) >= 1_000_000) return `$${(num / 1_000_000).toFixed(1)}M`;
        if (Math.abs(num) >= 1_000) return `$${(num / 1_000).toFixed(1)}K`;
        return `$${num.toLocaleString("en-US")}`;
      }
      return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(num);
    } else if (curr.includes("EUR") || curr.includes("€")) {
      if (compact) {
        if (Math.abs(num) >= 1_000_000) return `€${(num / 1_000_000).toFixed(1)}M`;
        if (Math.abs(num) >= 1_000) return `€${(num / 1_000).toFixed(1)}K`;
        return `€${num.toLocaleString("de-DE")}`;
      }
      return new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(num);
    } else if (curr.includes("GBP") || curr.includes("£")) {
      if (compact) {
        if (Math.abs(num) >= 1_000_000) return `£${(num / 1_000_000).toFixed(1)}M`;
        if (Math.abs(num) >= 1_000) return `£${(num / 1_000).toFixed(1)}K`;
        return `£${num.toLocaleString("en-GB")}`;
      }
      return new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP", maximumFractionDigits: 0 }).format(num);
    } else {
      // Default to INR
      if (compact) {
        if (Math.abs(num) >= 10_000_000) return `₹${(num / 10_000_000).toFixed(2)} Cr`;
        if (Math.abs(num) >= 100_000) return `₹${(num / 100_000).toFixed(1)}L`;
        if (Math.abs(num) >= 1_000) return `₹${(num / 1_000).toFixed(1)}K`;
        return `₹${num.toLocaleString("en-IN")}`;
      }
      return `₹${num.toLocaleString("en-IN")}`;
    }
  };

  const formatDate = (dateInput: string | Date | undefined | null): string => {
    if (!dateInput) return "—";
    try {
      const d = new Date(dateInput);
      if (isNaN(d.getTime())) return String(dateInput);
      const day = String(d.getDate()).padStart(2, "0");
      const month = String(d.getMonth() + 1).padStart(2, "0");
      const year = d.getFullYear();

      if (settings.dateFormat === "MM/DD/YYYY") {
        return `${month}/${day}/${year}`;
      } else if (settings.dateFormat === "YYYY-MM-DD") {
        return `${year}-${month}-${day}`;
      }
      return `${day}/${month}/${year}`;
    } catch {
      return String(dateInput);
    }
  };

  return (
    <SettingsContext.Provider value={{ settings, updateSettings, resetSettings, formatCurrency, formatDate }}>
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  const context = useContext(SettingsContext);
  if (!context) {
    return {
      settings: DEFAULT_SETTINGS,
      updateSettings: async () => {},
      resetSettings: () => {},
      formatCurrency: (amount: number, compact?: boolean) => {
        if (compact) {
          if (Math.abs(amount) >= 100_000) return `₹${(amount / 100_000).toFixed(1)}L`;
          return `₹${amount.toLocaleString("en-IN")}`;
        }
        return `₹${amount.toLocaleString("en-IN")}`;
      },
      formatDate: (d: any) => String(d || "—")
    };
  }
  return context;
}
