import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../../context/AuthContext';
import { FiUser, FiLock, FiEye, FiEyeOff, FiArrowRight } from 'react-icons/fi';
import { MdLocalHospital } from 'react-icons/md';
import './LoginScreen.css';

const LoginScreen = () => {
  const { t, i18n } = useTranslation();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [focusedField, setFocusedField] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [validationError, setValidationError] = useState(false);
  const { login } = useAuth();

  const changeLanguage = (lng) => {
    i18n.changeLanguage(lng);
  };

  const handleLogin = async () => {
    if (!username.trim() || !password.trim()) {
      setValidationError(true);
      setErrorMsg(t('login.errorEmptyFields'));
      return;
    }
    setLoading(true);
    setValidationError(false);
    setErrorMsg('');
    const result = await login(username, password);
    setLoading(false);
    if (!result.success) setErrorMsg(result.error || t('login.errorCredentials'));
  };

  const currentLang = i18n.language;
  const usernameInvalid = validationError && !username.trim();
  const passwordInvalid = validationError && !password.trim();
  const errorDescription = errorMsg ? 'login-error' : undefined;

  return (
    <div className="login-container">
      {/* Language Switcher */}
      <div className="lang-switcher">
        <button
          className={`lang-btn ${currentLang === 'es' ? 'lang-btn-active' : ''}`}
          onClick={() => changeLanguage('es')}
          type="button"
        >
          ES
        </button>
        <button
          className={`lang-btn ${currentLang === 'en' ? 'lang-btn-active' : ''}`}
          onClick={() => changeLanguage('en')}
          type="button"
        >
          EN
        </button>
      </div>

      {/* Brand */}
      <div className="brand-container">
        <div className="icon-container">
          <MdLocalHospital size={70} color="#fff" />
        </div>
        <h1 className="brand-title">OftalCore</h1>
        <p className="brand-subtitle">{t('login.brandSubtitle')}</p>
      </div>

      {/* Form */}
      <div className="form-container">
        <div className={`input-group${focusedField === 'username' ? ' input-group-focused' : ''} ${usernameInvalid ? 'input-group-invalid' : ''}`}>
          <FiUser size={22} color="#667eea" />
          <input
            className="input"
            placeholder={t('login.username')}
            aria-label={t('login.username')}
            aria-invalid={usernameInvalid}
            aria-describedby={usernameInvalid ? errorDescription : undefined}
            value={username}
            onChange={(e) => { setUsername(e.target.value); if (validationError) { setValidationError(false); setErrorMsg(''); } }}
            onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
            name="ineo-login-username"
            onFocus={() => setFocusedField('username')}
            onBlur={() => setFocusedField(null)}
            autoComplete="off"
            autoCapitalize="none"
            spellCheck={false}
            disabled={loading}
          />
        </div>

        <div className={`input-group${focusedField === 'password' ? ' input-group-focused' : ''} ${passwordInvalid ? 'input-group-invalid' : ''}`}>
          <FiLock size={22} color="#667eea" />
          <input
            className="input"
            placeholder={t('login.password')}
            aria-label={t('login.password')}
            aria-invalid={passwordInvalid}
            aria-describedby={passwordInvalid ? errorDescription : undefined}
            type={showPassword ? 'text' : 'password'}
            value={password}
            onChange={(e) => { setPassword(e.target.value); if (validationError) { setValidationError(false); setErrorMsg(''); } }}
            onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
            name="ineo-login-password"
            onFocus={() => setFocusedField('password')}
            onBlur={() => setFocusedField(null)}
            autoComplete="new-password"
            spellCheck={false}
            disabled={loading}
          />
          <button className="eye-btn" onClick={() => setShowPassword(!showPassword)} type="button"
            aria-label={showPassword ? t('login.hideCredential') : t('login.showCredential')}
            aria-pressed={showPassword}
            aria-pressed={showPassword}>
            {showPassword ? <FiEyeOff size={22} color="#a0aec0" /> : <FiEye size={22} color="#a0aec0" />}
          </button>
        </div>

        {errorMsg && <p id="login-error" className="error-text" role="alert" aria-live="assertive" aria-atomic="true">{errorMsg}</p>}

        <button className={`login-btn ${loading ? 'disabled' : ''}`} onClick={handleLogin} disabled={loading}>
          {loading ? (
            <span className="spinner" />
          ) : (
            <>
              <span>{t('login.loginButton')}</span>
              <FiArrowRight size={22} color="#fff" />
            </>
          )}
        </button>
      </div>

      <p className="footer-text">{t('login.footer')}</p>
    </div>
  );
};

export default LoginScreen;
