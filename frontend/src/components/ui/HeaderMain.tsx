import logo from "../../assets/images/logo-sans-texte.png";
import {useAuth} from "../../context/AuthContext";
import {useNavigate} from "react-router";

function HeaderMain() {
    const navigate = useNavigate();
    const {user, logout} = useAuth();
    const {first, last} = user as { first: string; last: string };

    function handleOnSignOut() {
        logout();
        navigate("/login");
    }

    return (
        <div className="navbar bg-primary shadow-sm flex justify-between px-4 py-1">
            <div className="flex items-center gap-4 ml-0">
                <img src={logo} alt="Logo CSEE" className="h-8 w-8 object-contain cursor-pointer"
                     onClick={() => navigate("/")}/>
                <p className="font-bold text-2xl text-white mb-1 cursor-pointer"
                   onClick={() => navigate("/")}>KIP</p>
            </div>


            <div className="dropdown dropdown-end">
                <div tabIndex={0} className="avatar avatar-placeholder">
                    <div className="bg-neutral text-neutral-content w-8 rounded-full pb-1">
                        <button className="hover:cursor-pointer">
                            <span
                                className="text-xs font-bold">{first.substring(0, 1).toUpperCase() + last.substring(0, 1).toUpperCase()}</span>
                        </button>

                    </div>
                </div>
                <ul tabIndex={0} className="dropdown-content menu bg-base-100 rounded-box z-1 w-auto p-2 shadow-sm">
                    <li>
                        <a className="text-nowrap" onClick={handleOnSignOut}>Se déconnecter</a>
                    </li>
                </ul>
            </div>


            {/*<ul className="dropdown menu w-52 rounded-box bg-base-100 shadow-sm"*/}
            {/*    popover="auto" id="popover-1" style={{positionAnchor: "--anchor-1"} /* as React.CSSProperties *!/>*/}
            {/*    <li><a>Item 1</a></li>*/}
            {/*    <li><a>Item 2</a></li>*/}
            {/*</ul>*/}
        </div>
    )
}

export default HeaderMain;