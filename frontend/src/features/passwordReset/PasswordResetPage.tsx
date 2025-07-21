import {useNavigate} from "react-router-dom";
import {useSearchParams} from "react-router";
import {type FormEvent, useRef, useState} from "react";
import TrainLoader from "../../components/ui/TrainLoader.tsx";
import {useAuth} from "../../context/AuthContext.tsx";
import Alert from "../../components/ui/Alert.tsx";

function PasswordResetPage() {
    const navigate = useNavigate();

    const {resetPassword} = useAuth();

    const passwordRef = useRef<HTMLInputElement>(null);
    const passwordConfirmRef = useRef<HTMLInputElement>(null);

    const [searchParams] = useSearchParams();
    const [message, setMessage] = useState("");
    const [error, setError] = useState(false);

    const token = searchParams.get("token");

    let loading: boolean = false;


    async function handleSubmit(e: React.FormEvent) {
        e.preventDefault();

        const password = passwordRef.current?.value || '';

        const hasValidPasswordLength = password.length >= 8;

        const hasUpperCase = /[A-Z]/.test(password);

        const hasLowerCase = /[a-z]/.test(password);

        const hasNumber = /[0-9]/.test(password);

        const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

        const isConfirmPassword = passwordConfirmRef.current?.value === passwordRef.current?.value;

        console.log("Password", password)
        console.log("Password conf", passwordConfirmRef.current?.value)
        const isValid =
            hasValidPasswordLength &&
            hasUpperCase &&
            hasLowerCase &&
            hasNumber &&
            hasSpecialChar &&
            isConfirmPassword;

        try{
            loading = true;
            if (!isValid) {
                setError(true);
                setMessage("Vérifier que les deux mots de passe sont identiques. Le mot de passe doit contenir:\nau moins 8 caractères,\nune majuscule,\nune minuscule,\nun chiffre\nun caractère spécial.");
                return;
            }
            if (!token) {
                setError(true);
                setMessage("Token de réinitialisation manquant.");
                return;
            }

            const res = await resetPassword(token, password);
            console.log(res);
            if (res?.status === 200) {
                setError(false);
                setMessage("Mot de passe réinitialisé avec succès ! Vous allez être redirigé vers la page de connexion.");
                setTimeout(() => navigate('/login'), 3000);
            } else {
                setError(true);
                setMessage("Échec de la réinitialisation du mot de passe. Veuillez réessayer.");
            }
        } catch (error) {
            console.error("Erreur lors de la réinitialisation du mot de passe :", error);
            setError(true);
            setMessage("Une erreur s'est produite. Veuillez réessayer plus tard.");
        } finally {
            loading = false;
        }
    }

    return (
        <div className="flex flex-col items-center">
            <fieldset className="fieldset bg-base-200 border-base-300 rounded-box w-xs border p-4">
                <legend className="fieldset-legend text-lg">Réinitialisation du mot de passe</legend>


                <label className="label">Nouveau mot de passe</label>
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
                <label className="label">Confirmation de votre mot de passe</label>
                <input
                    type="password"
                    className="input"
                    placeholder="Mot de passe"
                    ref={passwordConfirmRef}
                    onKeyDown={async e => {
                        if (!loading && e.key === 'Enter') {
                            e.preventDefault();
                            await handleSubmit(e as FormEvent);
                        }
                    }}
                />

                {message && <Alert message={message} type={error? "error": "success"}/>}

                <button
                    className="btn btn-primary mt-4"
                    disabled={loading}
                    onClick={handleSubmit}
                >
                    {loading ? 'Veuillez patienter...' : 'Réinitialiser votre mot de passe'}
                </button>
                {loading && <TrainLoader message="Veuillez patienter..."/>}
            </fieldset>
        </div>

    );
}

export default PasswordResetPage;