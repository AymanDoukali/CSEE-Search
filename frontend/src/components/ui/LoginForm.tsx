import {useAuth} from "../../context/AuthContext.tsx";
import {type FormEvent, useRef, useState} from "react";
import type {LoginCredentials} from "../../types/auth.tsx";
import {useNavigate} from "react-router";
import TrainLoader from "./TrainLoader.tsx";
import Alert from "./Alert.tsx";
import ResetPasswordModal from "./ResetPasswordModal.tsx";

function LoginForm() {
    const navigate = useNavigate();
    // 1. Grab the `login` method from context
    const {login} = useAuth();

    // 2. Local refs for form inputs
    const emailRef = useRef<HTMLInputElement>(null);
    const passwordRef = useRef<HTMLInputElement>(null);


    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);

    // 3. Handle form submission
    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        try {
            // Check if email and password are valid
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            // const csignauxEmailRegex = /^[^\s@]+@csignaux\.com$/;

            if (!emailRef.current?.value || !passwordRef.current?.value || passwordRef.current?.value.length < 8 || !emailRegex.test(emailRef.current.value)) {
                console.log("Email or password is invalid");
                setError('Veuillez remplir correctement tous les champs.');
                return;
            }

            // a) Calling the api with the credentials
            const creds: LoginCredentials = {
                email: emailRef.current?.value || '',
                password: passwordRef.current?.value || ''
            };

            setLoading(true);
            const user = await login(creds);
            console.log(user);

            console.log("Login successfully");
            // b) If successful, redirect or show success message
            navigate('/');
        } catch (err) {
            await new Promise(res => setTimeout(res, 3000));
            // setError('Échec de la connexion. Veuillez vérifier vos identifiants.\n' + (err.message || ''));
            if (err.status === 401) {
                await new Promise(res => setTimeout(res, 3000));

                setError('Échec de la connexion. Veuillez vérifier vos identifiants.');
            }
            else if (err.status === 403) {
                setError('Veuillez activer votre adresse email avant de vous connecter. Un mail de vérification vient de vous être envoyé.');
            }
            else{
                setError(err.response?.data?.detail || 'Une erreur est survenue lors de la connexion.');
            }
        } finally {
            setLoading(false);
            passwordRef.current.value = '';
        }
    };

    return (
        <fieldset className="fieldset bg-base-200 border-base-300 rounded-box w-xs border p-4">
            <legend className="fieldset-legend text-lg">Connexion</legend>

            <label className="label">Email</label>
            <input
                type="email"
                className="input validator"
                required
                placeholder="Email"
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
            <input
                type="password"
                className="input"
                placeholder="Mot de passe"
                ref={passwordRef}
                onKeyDown={async e => {
                    if (!loading && e.key === 'Enter') {
                        e.preventDefault();
                        await handleSubmit(e as FormEvent);
                    }
                }}
            />

            {error && <Alert message={error} type="error"/>}

            {/*Open Modal*/}
            {/* The button to open modal */}
            <label htmlFor="my_modal_7" className="label flex cursor-pointer hover:text-primary">Mot de passe oublié ?</label>

            {/* Put this part before </body> tag */}
            <input type="checkbox" id="my_modal_7" className="modal-toggle"/>
            <ResetPasswordModal/>
            {/*Open Modal*/}
            <button
                className="btn btn-primary mt-4"
                disabled={loading}
                onClick={handleSubmit}
            >
                {loading ? 'Veuillez patienter...' : 'Se connecter'}
            </button>

            <a
                className="label flex justify-center cursor-pointer hover:text-primary"
                onClick={() => navigate("/register")}
            >
                Créer un nouveau compte
            </a>
            {loading && <TrainLoader message="Veuillez patienter..." />}
        </fieldset>
    );
}

export default LoginForm