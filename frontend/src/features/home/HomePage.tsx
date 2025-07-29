import {useAuth} from "../../context/AuthContext.tsx";
import {useNavigate} from "react-router";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";

function HomePage() {
    const navigate = useNavigate();
    const {user} = useAuth();
    const {first, last} = user as { first: string, last: string };

    const upperCaseFirst = (str: string) => {
        if (!str) return '';
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    return (
        <div className="px-4">
            <Breadcrumbs links={[{label: "Acceuil", url: "/"}]}/>

            <div className="py-4">
                <h1 className="text-2xl font-bold">Bonjour {upperCaseFirst(first) + " " + upperCaseFirst(last)} !
                     <span
                        className="text-3xl"> &#x1F44B;</span></h1>


                <div>
                    {/*A la une*/}
                </div>

                <div>
                    {/*Formations suivis récéments*/}
                </div>

                <div
                    className="flex flex-row w-full gap-4 justify-center items-center flex-wrap mt-4 border-neutral-100 border-2 py-6 px-20 rounded-lg">
                    {/*Fonctionnalités */}
                    <button className="btn h-20 w-50 flex flex-col justify-center items-center"
                            onClick={() => navigate("/definitions")}>
                        Glossaire
                    </button>
                    <button className="btn h-20 w-50" onClick={()=> navigate("/learning")}>Formations</button>
                    <button className="btn h-20 w-50" onClick={()=> alert("coming soon...")}>Chatbot IA</button>
                    <button className="btn h-20 w-50" onClick={()=> alert("coming soon...")}>Ressources</button>
                    <button className="btn h-20 w-50" onClick={()=> alert("coming soon...")}>Admin</button>
                </div>

            </div>
        </div>

    );
}

export default HomePage;