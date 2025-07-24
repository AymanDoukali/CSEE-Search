import {useEffect, useState} from "react";
import {useDefinitions} from "../../context/DefinitionsContext.tsx";
import type {Objet} from "../../types/definitions.tsx";
import {useNavigate} from "react-router";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";

function DefinitionsPage() {
    const navigate = useNavigate();

    const {getDefinitions} = useDefinitions();

    const [searchTerm, setSearchTerm] = useState("");

    const [defs, setDefs] = useState<Objet[]>([]);

    useEffect(() => {
        const fetchDefinitions = async () => {
            try {
                const definitions = await getDefinitions();
                definitions.sort((a, b) => a.objet.localeCompare(b.objet)); // Sort by object name
                setDefs(definitions);
                console.log(definitions);
            } catch (error) {
                console.error("Failed to fetch definitions:", error);
            }
        };
        fetchDefinitions();
    }, [getDefinitions]);

    function handleClick(e: React.MouseEvent<HTMLTableCellElement>) {
        e.preventDefault();
        const objectName = (e.target as HTMLTableCellElement).innerHTML;
        console.log(objectName);
        navigate('/definitions/' + objectName);
    }

    return (
        <div className="px-4">
            <Breadcrumbs links={[
                {label: "Acceuil", url: "/"},
                {label: "Glossaire technique", url: "/definitions"}]}/>
            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Glossaire technique</h1>
            {/*<p>This page will display definitions of various terms.</p>*/}
            <div className="flex flex-col justify-center gap-2 md:flex-row md:justify-between">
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
                           placeholder="Rechercher un objet, une définition ou un mot-clé..."
                           onChange={(e) => setSearchTerm(e.target.value)}

                    />
                </label>
                <button className="btn btn-square btn-primary hover:scale-105"
                onClick={() => navigate('/definitions/new')}>
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
                         stroke="currentColor" className="size-6">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M12 4.5v15m7.5-7.5h-15"/>
                    </svg>
                </button>
            </div>
            <div className="overflow-x-auto py-4">
                <table className="table">
                    {/* head */}
                    <thead>
                    <tr>
                    <th></th>
                        <th>Objet</th>
                        <th>Définition</th>
                        <th>Mots-clés</th>
                        {/*<th>Photos disponibles</th>*/}
                    </tr>
                    </thead>
                    <tbody>
                    {defs.filter((def: Objet) => {
                        const searchLower = searchTerm.toLowerCase();
                        return def.objet.toLowerCase().includes(searchLower) ||
                            def.definition.toLowerCase().includes(searchLower) ||
                            def.mots_cles.some((keyword) => keyword.toLowerCase().includes(searchLower));
                    })
                        .map((def, index) => (
                            <tr key={index} className="hover:bg-base-200">
                                <th>{index + 1}</th>
                                <td className="hover:cursor-pointer hover:text-primary"
                                    onClick={(e) => handleClick(e)}>{def.objet}</td>
                                <td>{def.definition}</td>
                                <td>{def.mots_cles}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

export default DefinitionsPage;