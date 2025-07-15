import {useAuth} from "../../context/AuthContext.tsx";
import {useRef, useState} from "react";
import type {SignUpCredentials} from "../../types/auth.tsx";
import {useNavigate} from "react-router";
import TrainLoader from "./TrainLoader.tsx";
import Alert from "./Alert.tsx";

function RegisterForm() {
    const navigate = useNavigate();
    // 1. Grab the `signUp` method from context
    const {signUp} = useAuth();

    // 2. Local refs for form inputs
    const firstNameRef = useRef<HTMLInputElement>(null);
    const lastNameRef = useRef<HTMLInputElement>(null);
    const emailRef = useRef<HTMLInputElement>(null);
    const passwordRef = useRef<HTMLInputElement>(null);


    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState<boolean | false>(false);

    // 3. Handle form submission
    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(false);

        try {
            // Check if all fields are filled and valid
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!firstNameRef.current?.value ||
                !lastNameRef.current?.value ||
                !emailRef.current?.value ||
                !passwordRef.current?.value ||
                passwordRef.current.value.length < 8 ||
                !emailRegex.test(emailRef.current.value)||
                !/[A-Z]/.test(passwordRef.current.value) || // at least one uppercase
                !/[a-z]/.test(passwordRef.current.value) || // at least one lowercase
                !/[0-9]/.test(passwordRef.current.value) || // at least one digit
                !/[!@#$%^&*(),.?":{}|<>]/.test(passwordRef.current.value) /*at least one special character) */){
                console.log("Invalid input");
                setError('Veuillez remplir correctement tous les champs :\n' +
                    'Le prénom et le nom ne doivent contenir que des lettres.\n' +
                    'L\'email doit être valide et se terminer par @csignaux.com.\n' +
                    'Le mot de passe doit contenir au moins 8 caractères.');
                return;
            }

            setLoading(true);
            // a) Calling the api with the credentials
            const signUpData: SignUpCredentials = {
                first: firstNameRef.current?.value || '',
                last: lastNameRef.current?.value || '',
                email: emailRef.current?.value || '',
                password: passwordRef.current?.value || ''
            };
            await signUp(signUpData);
            setSuccess(true);
            console.log("signUp successfully");
            setTimeout(() => navigate('/login'), 2000);
            // b) If successful, redirect or show success message
            // navigate('/login');
        } catch (err) {
            console.error(err);
            if (err.status === 409){
                setError('Un compte avec cet email existe déjà. Veuillez en choisir un autre.');
            }
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <fieldset className="fieldset bg-base-200 border-base-300 rounded-box w-xs border p-4 my-4">
            <legend className="fieldset-legend text-lg">Inscription</legend>
            <label className="label">Prénom</label>
            <input type="text" className="input validator" required
                   placeholder="Prénom"
                   pattern="^[a-zA-ZÀ-ÿ' -]+$"
                   title="Le prénom ne doit contenir que des lettres"
                   ref={firstNameRef}
                   onKeyDown={e => {
                       if (e.key === 'Enter') {
                           e.preventDefault();
                           const form = e.currentTarget.closest('fieldset');
                           const elements = Array.from(form?.elements || []);
                           const index = elements.indexOf(e.currentTarget);
                           (form?.elements[index + 1] as HTMLElement)?.focus();
                       }
                   }}
            />

            <label className="label">Nom</label>
            <input type="text" className="input validator" required
                   placeholder="Nom"
                   pattern="^[a-zA-ZÀ-ÿ' -]+$"
                   title="Le nom ne doit contenir que des lettres"
                   ref={lastNameRef}
                   onKeyDown={e => {
                       if (e.key === 'Enter') {
                           e.preventDefault();
                           const form = e.currentTarget.closest('fieldset');
                           const elements = Array.from(form?.elements || []);
                           const index = elements.indexOf(e.currentTarget);
                           (form?.elements[index + 1] as HTMLElement)?.focus();
                       }
                   }}
            />

            <label className="label">Email</label>
            <input type="email" className="input validator" required placeholder="Email"
                // pattern="^[a-zA-Z0-9._%+-]+@csignaux\.com$"
                   title="L'adresse email doit être valide et se terminer par @csignaux.com"
                   ref={emailRef}
                   onKeyDown={e => {
                       if (e.key === 'Enter') {
                           e.preventDefault();
                           const form = e.currentTarget.closest('fieldset');
                           const elements = Array.from(form?.elements || []);
                           const index = elements.indexOf(e.currentTarget);
                           (form?.elements[index + 1] as HTMLElement)?.focus();
                       }
                   }}
            />

            <label className="label">Mot de passe</label>
            <input type="password" className="input validator" required placeholder="Mot de passe" minLength={12}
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
            <button className="btn btn-primary mt-4"
                    disabled={loading}
                    onClick={handleSubmit}
            >{loading ? 'Veuillez patienter...' : "S'inscrire"}
            </button>

            <a className="label flex justify-center cursor-pointer hover:text-primary"
               onClick={() => navigate('/login')}>Avez-vous déjà un compte ?</a>
            {loading && <TrainLoader/>}
            {success && <Alert message={"Inscription réussie ! Vous pouvez maintenant vous connecter."} type="success"/>}
        </fieldset>
    )
}

export default RegisterForm