import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import {useAdminActions} from "../../context/AdminActions.tsx";
import {useEffect, useState} from "react";
import type {User} from "../../types/auth.tsx";
import type {UsersProgress} from "../../types/adminActions.tsx";

function AdminUsers() {
    const [users, setUsers] = useState<User[] | []>([]);
    const [userSearch, setUserSearch] = useState<string>("");
    const [searchProgress, setSearchProgress] = useState<string>("");
    const {
        getUsers,
        metiers,
        updateUserMetier,
        updateUserRole,
        getUsersProgress
    } = useAdminActions();

    const [usersProgress, setUsersProgress] = useState<UsersProgress[]>([]);

    useEffect(() => {
        const fetchUsers = async () => {
            try {
                const res = await getUsers();
                setUsers(res);
            } catch (error) {
                console.log(error);
                alert("Une erreur s'est produite au moment de la récupération des données des utilisateurs")
            }
        }
        fetchUsers();
    }, [getUsers])

    useEffect(() => {
        const fetchUsersProgress = async () => {
            try {
                const res = await getUsersProgress();
                setUsersProgress(res);
            } catch (error) {
                console.log(error);
                alert("Une erreur s'est produite au moment de la récupération des données de progression des utilisateurs")
            }
        }
        fetchUsersProgress();
    }, [getUsersProgress]);

    return (
        <div className="px-4">
            <Breadcrumbs links={[
                {label: "Accueil", url: "/"},
                {label: "Admin : Gestion utilisateur", url: "/admin/users"}]}/>
            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Gestion des utilisateurs</h1>

            <div className="">
                <legend className="fieldset-legend">Liste des utilisateurs :</legend>

                <p className="text-center text-sm md:text-base">
                    Vous pouvez ici gérer les utilisateurs de la plateforme, modifier leurs rôles et métiers.
                    <br/>
                    <span className="text-error">Attention : toute modification est définitive !</span>
                </p>
            </div>
            {/*Search Bar*/}
            <div className="fieldset flex flex-col justify-center gap-2 md:flex-row md:justify-between">
                <label className="input mx-auto w-full">
                    <svg className="h-[1em] opacity-50" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                        <g
                            strokeLinejoin="round"
                            strokeLinecap="round"
                            strokeWidth="2.5"
                            fill="none"
                            stroke="currentColor"
                        >
                            <circle cx="11" cy="11" r="8"></circle>
                            <path d="m21 21-4.3-4.3"></path>
                        </g>
                    </svg>
                    <input type="search"
                           className="w-full"
                           required
                           placeholder="Rechercher un prénom, un nom, un rôle ou un métier..."
                           onChange={(e) => setUserSearch(e.target.value)}

                    />
                </label>
            </div>

            {/*Users' Table*/}
            <div className="overflow-x-auto py-4" style={{maxHeight: 300, overflowY: "auto"}}>
                <table className="table">
                    {/* head */}
                    <thead>
                    <tr>
                        <th></th>
                        <th>Prénom</th>
                        <th>Nom</th>
                        <th>Email</th>
                        <th>Rôle</th>
                        <th>Métier</th>
                    </tr>
                    </thead>
                    <tbody>
                    {users.filter((user: User) => {
                        const searchLower = userSearch.toLowerCase();
                        return user.first.toLowerCase().includes(searchLower) ||
                            user.last.toLowerCase().includes(searchLower) ||
                            (user.metier ? user.metier?.toLowerCase().includes(searchLower) : "aucun".includes(searchLower)) ||
                            user.role.toLowerCase().includes(searchLower)
                    })
                        .map((user, index) => (
                            <tr key={index} className="hover:bg-base-200">
                                <th>{index + 1}</th>
                                <td>{user.first}</td>
                                <td>{user.last}</td>
                                <td>{user.email}</td>
                                {/*<td>{user.role}</td>*/}
                                <td>
                                    <div className="dropdown">
                                        <label tabIndex={0} className="btn btn-ghost w-[140px]">
                                            {users[index].role}
                                        </label>
                                        <ul tabIndex={0}
                                            className="dropdown-content menu p-2 shadow bg-base-100 rounded-box w-52">
                                            {["utilisateur", "contributeur", "admin"].map((roleOption) => (
                                                <li key={roleOption}>
                                                    <button
                                                        className={users[index].role === roleOption ? "active" : ""}
                                                        onClick={async () => {
                                                            const updatedUsers = [...users];
                                                            updatedUsers[index].role = roleOption;
                                                            try {
                                                                const updatedUser = await updateUserRole(user.id, roleOption);
                                                                console.log(updatedUser);
                                                            } catch (error) {
                                                                console.error("Error updating user role:", error);
                                                                alert("Une erreur s'est produite lors de la mise à jour du rôle de l'utilisateur");
                                                            }
                                                            setUsers(updatedUsers);
                                                        }}
                                                        type="button"
                                                    >
                                                        {roleOption}
                                                    </button>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                </td>
                                {/*<td>{user.metier || "Aucun"}</td>*/}
                                <td>
                                    <div className="dropdown">
                                        <label tabIndex={0} className="btn btn-ghost w-[140px]">
                                            {users[index].metier || "Aucun"}
                                        </label>
                                        <ul tabIndex={0}
                                            className="dropdown-content menu p-2 shadow bg-base-100 rounded-box w-52">
                                            {
                                                metiers.map((metierOption, metierIndex) => (
                                                    <li key={metierIndex}>
                                                        <button
                                                            className={users[index].metier === metierOption.name ? "active" : ""}
                                                            onClick={async () => {
                                                                const updatedUsers = [...users];
                                                                updatedUsers[index].metier = metierOption.name;
                                                                try {
                                                                    const updatedUser = await updateUserMetier(user.id, metierOption.name);
                                                                    console.log(updatedUser);
                                                                } catch (error) {
                                                                    console.error("Error updating user metier:", error);
                                                                    alert("Une erreur s'est produite lors de la mise à jour du métier de l'utilisateur");
                                                                }
                                                                setUsers(updatedUsers);
                                                            }}
                                                            type="button"
                                                        >
                                                            {metierOption.name || "Aucun"}
                                                        </button>
                                                    </li>
                                                ))}
                                        </ul>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/*Progress table*/}

                <legend className="fieldset-legend mt-10">Progrès des utilisateurs :</legend>

            <div className="fieldset flex flex-col justify-center gap-2 md:flex-row md:justify-between">
                <label className="input mx-auto w-full">
                    <svg className="h-[1em] opacity-50" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                        <g
                            strokeLinejoin="round"
                            strokeLinecap="round"
                            strokeWidth="2.5"
                            fill="none"
                            stroke="currentColor"
                        >
                            <circle cx="11" cy="11" r="8"></circle>
                            <path d="m21 21-4.3-4.3"></path>
                        </g>
                    </svg>
                    <input type="search"
                           className="w-full"
                           required
                           placeholder="Rechercher un prénom, un nom, un nom complet, un module, un statut..."
                           onChange={(e) => setSearchProgress(e.target.value)}

                    />
                </label>
            </div>

            <div className="overflow-x-auto py-4 mb-4" style={{maxHeight: 300, overflowY: "auto"}}>
                <table className="table">
                    {/* head */}
                    <thead>
                    <tr>
                        <th>Utilisateur</th>
                        <th>Module</th>
                        <th>Statut</th>
                        <th>Date de validation</th>
                        <th>Validé par</th>
                    </tr>
                    </thead>
                    <tbody>
                    {usersProgress.filter((progress: UsersProgress) => {
                        const searchLower = searchProgress.toLowerCase();
                        return progress.first.toLowerCase().includes(searchLower) ||
                            progress.last.toLowerCase().includes(searchLower) ||
                            progress.module_name.toLowerCase().includes(searchLower) ||
                            progress.status.toLowerCase().includes(searchLower) ||
                            (progress.first + " " + progress.last).toLowerCase().includes(searchLower) ||
                            (progress.last + " " + progress.first).toLowerCase().includes(searchLower)
                    })
                        .map((progress: UsersProgress, index) => (
                            <tr key={index} className="hover:bg-base-200">
                                <th>{progress.first + " " + progress.last}</th>
                                <th>{progress.module_name}</th>
                                <th>{progress.status}</th>
                                <td>{progress.date_of_validation && new Date(progress.date_of_validation).toLocaleDateString("fr-FR") || "Pas encore"}</td>
                                <td>{progress.validator_first && progress.validator_first + " " + progress.validator_last || "Pas encore"}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    )
}

export default AdminUsers