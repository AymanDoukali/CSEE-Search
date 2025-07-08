function LoginForm() {
    return (
        <fieldset className="fieldset bg-base-200 border-base-300 rounded-box w-xs border p-4">
            <legend className="fieldset-legend text-lg">Connexion</legend>

            <label className="label">Email</label>
            <input type="email" className="input validator" required placeholder="Email"
                   pattern="^[a-zA-Z0-9._%+-]+@csignaux\.com$"
                   title="doit être une adresse email CSEE valide se terminant par @csignaux.com"
            />

            <label className="label">Mot de passe</label>
            <input type="password" className="input" placeholder="Mot de passe" />

            <a className="label" href="/"> Mot de passe oublié ?</a>

            <button className="btn btn-primary mt-4">Se connecter</button>

            <a className="label flex justify-center" href="/">Créer un nouveau compte</a>
        </fieldset>
    )
}

export default LoginForm