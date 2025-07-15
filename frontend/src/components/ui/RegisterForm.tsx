import {useAuth} from "../../context/AuthContext.tsx";
import {useRef, useState} from "react";
import type {SignUpCredentials} from "../../types/auth.tsx";
import {useNavigate} from "react-router";
import TrainLoader from "./TrainLoader.tsx";
import Alert from "./Alert.tsx";

function RegisterForm() {
    const navigate = useNavigate();
    const {signUp} = useAuth();

    const firstNameRef = useRef<HTMLInputElement>(null);
    const lastNameRef = useRef<HTMLInputElement>(null);
    const emailRef = useRef<HTMLInputElement>(null);
    const passwordRef = useRef<HTMLInputElement>(null);

    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState(false);

    const validateInputs = () => {
        const firstName = firstNameRef.current?.value || '';
        const lastName = lastNameRef.current?.value || '';
        const email = emailRef.current?.value || '';
        const password = passwordRef.current?.value || '';

        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        const isValid =
            firstName &&
            lastName &&
            email &&
            password.length >= 8 &&
            emailRegex.test(email) &&
            /[A-Z]/.test(password) &&
            /[a-z]/.test(password) &&
            /[0-9]/.test(password) &&
            /[!@#$%^&*(),.?":{}|<>]/.test(password);

        return isValid;
    };

    const handleEnterKey = (e: React.KeyboardEvent<HTMLInputElement>) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            const form = e.currentTarget.closest('fieldset');
            const elements = Array.from(form?.elements || []);
            const index = elements.indexOf(e.currentTarget);
            (form?.elements[index + 1] as HTMLElement)?.focus();
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(false);

        if (!validateInputs()) {
            setError(
                'Veuillez remplir correctement tous les champs :\n' +
                'Le prénom et le nom ne doivent contenir que des lettres.\n' +
                "L'email doit être valide et se terminer par @csignaux.com.\n" +
                'Le mot de passe doit contenir au moins 8 caractères.'
            );
            return;
        }

        setLoading(true);
        try {
            const signUpData: SignUpCredentials = {
                first: firstNameRef.current?.value || '',
                last: lastNameRef.current?.value || '',
                email: emailRef.current?.value || '',
                password: passwordRef.current?.value || ''
            };
            await signUp(signUpData);
            setSuccess(true);
            setTimeout(() => navigate('/login'), 2000);
        } catch (err) {
            console.error(err);
            if (typeof err === 'object' && err !== null && 'status' in err && (err as any).status === 409) {
                setError('Un compte avec cet email existe déjà. Veuillez en choisir un autre.');
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <fieldset className="fieldset bg-base-200 border-base-300 rounded-box w-xs border p-4 my-4">
            <legend className="fieldset-legend text-lg">Inscription</legend>
            <label className="label">Prénom</label>
            <input
                type="text"
                className="input validator"
                required
                placeholder="Prénom"
                pattern="^[a-zA-ZÀ-ÿ' -]+$"
                title="Le prénom ne doit contenir que des lettres"
                ref={firstNameRef}
                onKeyDown={handleEnterKey}
            />

            <label className="label">Nom</label>
            <input
                type="text"
                className="input validator"
                required
                placeholder="Nom"
                pattern="^[a-zA-ZÀ-ÿ' -]+$"
                title="Le nom ne doit contenir que des lettres"
                ref={lastNameRef}
                onKeyDown={handleEnterKey}
            />

            <label className="label">Email</label>
            <input
                type="email"
                className="input validator"
                required
                placeholder="Email"
                title="L'adresse email doit être valide et se terminer par @csignaux.com"
                ref={emailRef}
                onKeyDown={handleEnterKey}
            />

            <label className="label">Mot de passe</label>
            <input
                type="password"
                className="input validator"
                required
                placeholder="Mot de passe"
                minLength={12}
                pattern="(?=.*\d)(?=.*[a-z])(?=.*[A-Z]).{8,}"
                title="Le mot de passe doit inclure au moins 8 caractères, incluant au moins une majuscule, une minuscule et un chiffre"
                ref={passwordRef}
                onKeyDown={async e => {
                    if (!loading && e.key === 'Enter') {
                        e.preventDefault();
                        await handleSubmit(e as React.FormEvent);
                    }
                }}
            />

            {error && <Alert message={error} type="error"/>}
            <button
                className="btn btn-primary mt-4"
                disabled={loading}
                onClick={handleSubmit}
            >
                {loading ? 'Veuillez patienter...' : "S'inscrire"}
            </button>

            <a
                className="label flex justify-center cursor-pointer hover:text-primary"
                onClick={() => navigate('/login')}
            >
                Avez-vous déjà un compte ?
            </a>
            {loading && <TrainLoader/>}
            {success && (
                <Alert
                    message={"Inscription réussie ! Vous pouvez maintenant vous connecter."}
                    type="success"
                />
            )}
        </fieldset>
    );
}

export default RegisterForm