import {useAuth} from "../../context/AuthContext.tsx";
import TrainLoader1 from "../../components/ui/TrainLoader1.tsx";
import TrainLoader2 from "../../components/ui/TrainLoader2.tsx";
import TrainLoader3 from "../../components/ui/TrainLoader3.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";
import {useState} from "react";

function HomePage() {
    const {logout, user} = useAuth();
    const [loading, setLoading] = useState(true);
    setTimeout(()=> setLoading(false), 5000);

    return (
        <div>
            <h1>Welcome to the Home Page</h1>
            <p>This is the main page of our application.</p>
            <br/>
            <p>You are logged in as:</p>
            <p>{`Hi ${user?.first} ${user?.last}`}</p>
            {loading && <TrainLoader/>}

            <button className="btn" onClick={() => logout()}>Log out</button>
        </div>
    );
}

export default HomePage;