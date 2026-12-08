/**
 * Формы авторизации: регистрация (вход добавится на шаге 1.9).
 * Auth forms: registration (login is added in step 1.9).
 */

// Понятные сообщения для ошибок валидации (422) по полям
// Human-readable messages for validation errors (422) per field
const FIELD_MESSAGES = {
  email: "Введите корректный email",
  username: "Имя: 3–50 символов, латинские буквы, цифры, точка, _ или -",
  password: "Пароль: от 8 символов, не больше 72 байт",
};

/** Очищает все сообщения об ошибках формы / Clears all form error messages */
function clearErrors(form) {
  form.querySelectorAll(".form__error").forEach((el) => {
    el.textContent = "";
  });
  form.querySelectorAll(".form__input").forEach((el) => {
    el.removeAttribute("aria-invalid");
  });
}

/** Показывает ошибку под полем / Shows an error under a field */
function showFieldError(field, message) {
  const errorEl = document.getElementById(`error-${field}`);
  const input = document.getElementById(field);
  if (errorEl) errorEl.textContent = message;
  if (input) input.setAttribute("aria-invalid", "true");
}

/** Общая ошибка формы / Common form error */
function showCommonError(message) {
  document.getElementById("error-common").textContent = message;
}

const registerForm = document.getElementById("register-form");

if (registerForm) {
  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearErrors(registerForm);

    const data = Object.fromEntries(new FormData(registerForm));

    // Проверка совпадения паролей на клиенте / Client-side password match check
    if (data.password !== data.password2) {
      showFieldError("password2", "Пароли не совпадают");
      return;
    }

    const submitButton = registerForm.querySelector(".form__submit");
    submitButton.disabled = true;

    try {
      const response = await fetch("/api/v1/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: data.email.trim(),
          username: data.username.trim(),
          password: data.password,
        }),
      });

      if (response.status === 201) {
        // Успех: прячем форму, показываем сообщение / Success: hide form, show message
        registerForm.hidden = true;
        document.querySelector(".auth-card__switch").hidden = true;
        document.getElementById("register-success").hidden = false;
        return;
      }

      const body = await response.json().catch(() => ({}));

      if (response.status === 409) {
        // Занят email или имя / Email or username taken
        const field = body.detail?.includes("email") ? "email" : "username";
        showFieldError(field, body.detail);
      } else if (response.status === 422 && Array.isArray(body.detail)) {
        // Ошибки валидации Pydantic: loc = ["body", "<поле>"]
        // Pydantic validation errors: loc = ["body", "<field>"]
        body.detail.forEach((err) => {
          const field = err.loc?.[1];
          showFieldError(field, FIELD_MESSAGES[field] || err.msg);
        });
      } else {
        showCommonError("Не удалось создать аккаунт. Попробуйте ещё раз.");
      }
    } catch {
      showCommonError("Нет соединения с сервером. Попробуйте ещё раз.");
    } finally {
      submitButton.disabled = false;
    }
  });
}