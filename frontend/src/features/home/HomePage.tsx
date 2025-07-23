import {useAuth} from "../../context/AuthContext.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";
import {useNavigate} from "react-router";

function HomePage() {
    const navigate = useNavigate();
    const {logout, user} = useAuth();
    // const [loading, setLoading] = useState(true);

    return (
        <div>
            <h1>Welcome to the Home Page</h1>
            <p>This is the main page of our application.</p>
            <br/>
            <p>You are logged in as:</p>
            <p>{`Hi ${user?.first} ${user?.last}`}</p>
            {/*{loading && <TrainLoader/>}*/}

            <button className="btn" onClick={() => logout()}>Log out</button>
            <button className="btn" onClick={() => navigate("/definitions")}>Definitions</button>
        </div>
    );
}

export default HomePage;