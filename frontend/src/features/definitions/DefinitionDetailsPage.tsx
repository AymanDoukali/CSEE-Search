import {useNavigate, useParams} from "react-router";
import {useEffect, useState} from "react";
import {useDefinitions} from "../../context/DefinitionsContext.tsx";
import type {Objet} from "../../types/definitions.tsx";
import {useAuth} from "../../context/AuthContext.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import Alert from "../../components/ui/Alert.tsx";


function DefinitionDetailsPage(props: { isNew: boolean; }) {
    const navigate = useNavigate();
    const {objectName} = useParams<{ objectName: string }>();
    const {user} = useAuth();
    const isContribOrAdmin = user?.role === 'admin' || user?.role === 'contributeur';
    const [readOnly, setReadOnly] = useState<boolean>(!props.isNew);
    const {
        getDefinitionDetails,
        getObjectImages,
        getImage,
        deleteDefinition,
        updateDefinition,
        addDefinition
    } = useDefinitions();
    const [definition, setDefinition] = useState<Objet>({
        definition: "",
        dossier: false,
        id: 0,
        in_refs: [],
        mots_cles: [],
        objet: "",
        photos: [],
        principes: [],
        pt_refs: []
    });
    const [alertMessage, setAlertMessage] = useState<string>("");
    const [alertType, setAlertType] = useState<"alert-success" | "alert-error" | "alert-info" | "alert-warning">("success");
    const [showAlert, setShowAlert] = useState<boolean>(false);
    const [loading, setLoading] = useState(!props.isNew);

    if (props.isNew && !isContribOrAdmin){
        navigate("/definitions");
    }
    useEffect(() => {
        if (!props.isNew) {
            const fetchDefinitionDetails = async () => {
                if (objectName) {
                    try {
                        const definitionDetails = await getDefinitionDetails(objectName);
                        // Here you can set the state to display the details in your component
                        setDefinition({...definitionDetails});

                        if (definition.dossier) {
                            const {images} = await getObjectImages(objectName);

                            const urls = await Promise.all(images.map(async (image: string) => {
                                return await getImage(objectName, image);
                            }));

                            setDefinition(prev => ({...prev, photos: urls || []}));
                        }
                    } catch (error) {
                        console.error("Failed to fetch definition details:", error);
                        navigate("/definitions");
                    } finally {
                        setLoading(false);
                    }
                }
            }
            fetchDefinitionDetails();
        }
    }, [definition.dossier, getDefinitionDetails, getImage, getObjectImages, navigate, objectName, props.isNew]);

    async function handleOnDelete() {
        try {
            if (objectName) {
                await deleteDefinition(objectName);
                setAlertMessage(`L'objet "${objectName}" a été supprimée avec succès.`);
                setAlertType("alert-info");
                setShowAlert(true);
                setTimeout(() => {
                    navigate("/definitions");
                }, 3000);
            }
        } catch (error) {
            console.error("Failed to delete definition:", error);
            setAlertMessage(`Erreur lors de la suppression de l'objet "${objectName}\n${error.message}"`);
            setAlertType("alert-error");
        }
    }

    async function handleOnSaveUpdate() {
        setReadOnly(!readOnly)
        if (!readOnly && objectName) {
            const updateData = {
                definition: definition.definition,
                dossier: definition.dossier,
                mots_cles: definition.mots_cles,
                in_refs: definition.in_refs,
                pt_refs: definition.pt_refs,
                principes: definition.principes
            };
            const res = await updateDefinition(objectName || "", updateData)
            if (res) {
                setAlertMessage(`L'objet "${objectName}" a été mis à jour avec succès.`);
                setAlertType("alert-success");
                setShowAlert(true);
                setTimeout(() => {
                    setShowAlert(false);
                }, 3000);
            } else {
                setAlertMessage(`Erreur lors de la mise à jour de l'objet "${objectName}"`);
                setAlertType("alert-error");
            }
        }
    }

    async function handleOnAdd() {
        const newDefinition = {
            definition: definition.definition,
            dossier: false,
            in_refs: definition.in_refs,
            mots_cles: definition.mots_cles,
            objet: definition.objet,
            principes: definition.principes,
            pt_refs: definition.pt_refs
        }
        try {
            const res = await addDefinition(newDefinition);
            if (res) {
                setAlertMessage(`L'objet "${res.objet}" a été ajouté avec succès.`);
                setAlertType("alert-success");
                setShowAlert(true);
                setTimeout(() => {
                    navigate(`/definitions`);
                }, 3000);
            } else {
                setAlertMessage(`Erreur lors de l'ajout de l'objet "${definition.objet}"`);
                setAlertType("alert-error");
            }
        } catch (error) {
            console.error("Failed to add definition:", error);
            setAlertMessage(`Erreur lors de l'ajout de l'objet "${definition.objet}\n${error.message}"`);
            setAlertType("alert-error");
        }
    }

    return (
        <div className="fieldset px-4 mb-4">
            {loading && <TrainLoader/>}
            <Breadcrumbs links={[
                {label: "Acceuil", url: "/"},
                {label: "Glossaire technique", url: "/definitions"},
                {label: objectName || definition.objet}]}/>
            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Glossaire technique
                : {objectName && objectName.substring(0, 1).toUpperCase() + objectName.substring(1) || definition.objet}</h1>
            <div>
                <legend className="fieldset-legend">Objet</legend>
                <input type="text"
                       className="input join-item w-full"
                       placeholder="Objet"
                       readOnly={!props.isNew}
                       onChange={(e) => setDefinition({...definition, objet: e.target.value})}
                       value={definition.objet}
                />

                <legend className="fieldset-legend">Définition</legend>
                <textarea className="textarea w-full m-0"
                          placeholder="Définition"
                          value={definition.definition}
                          onChange={(e) => setDefinition({...definition, definition: e.target.value})}
                          readOnly={readOnly}
                ></textarea>


                <legend className="fieldset-legend">Mots-clés associés</legend>

                <textarea className="textarea w-full m-0"
                          placeholder="Mots-clés associés"
                          value={definition.mots_cles.join("\n")}
                          onChange={e => setDefinition({...definition, mots_cles: e.target.value.split("\n")})}
                          readOnly={readOnly}
                ></textarea>

                <legend className="fieldset-legend">Références IN</legend>
                <textarea className="textarea w-full m-0"
                          placeholder="Références IN"
                          value={definition.in_refs.join("\n")}
                          onChange={e => setDefinition({...definition, in_refs: e.target.value.split("\n")})}
                          readOnly={readOnly}
                ></textarea>

                <legend className="fieldset-legend">Références PT</legend>
                <textarea className="textarea w-full m-0"
                          placeholder="Références PT"
                          value={definition.pt_refs.join("\n")}
                          onChange={e => setDefinition({...definition, pt_refs: e.target.value.split("\n")})}
                          readOnly={readOnly}
                ></textarea>

                <legend className="fieldset-legend">Principes</legend>
                <textarea className="textarea w-full m-0"
                          placeholder="Principes"
                          value={definition.principes.join("\n")}
                          onChange={e => setDefinition({...definition, principes: e.target.value.split("\n")})}
                          readOnly={readOnly}
                ></textarea>


            </div>

            {
                !props.isNew &&
                <>
                    <legend className="fieldset-legend">Images</legend>
                    <div className="flex flex-wrap justify-center items-center gap-4 py-4 bg-base-200 rounded-lg shadow-md">
                        {definition.photos?.length > 0
                            ? definition.photos.map((photo, i) => (
                                <div key={i}
                                     className="w-32 h-32 md:w-40 md:h-40 flex items-center justify-center bg-white rounded-lg overflow-hidden shadow">
                                    <img
                                        src={photo}
                                        alt={`Photo ${i + 1}`}
                                        className="w-full h-full object-cover transition-transform duration-300 hover:scale-120"
                                    />
                                </div>
                            ))
                            : <p className="text-gray-500 text-center w-full py-8">Aucune image disponible pour cet objet.</p>
                        }
                    </div>
                </>
            }


            {isContribOrAdmin && (
                <>
                    <div className="p-4 pt-2 bg-base-100/50 rounded-lg shadow-sm flex items-center justify-between">
                        <div>
                            <legend className="fieldset-legend">Panel Contributeur/Admin</legend>
                            <p className="text-info">Ce panel est uniquement visible pour les admins et les
                                contributeurs</p>
                            <p className="text-info">Séparer les mots-clés, IN, PT et principes par un retour à la
                                ligne</p>
                            <p className="text-info">Ajouter ou supprimer des photos directement depuis le dossier
                                "images/{objectName || definition.objet}"</p>
                        </div>
                        {!props.isNew ?
                            <div
                                className="flex flex-col md:flex-row justify-end items-stretch md:items-center md:mt-8 mt-10 gap-2 md:gap-4">
                                <button
                                    className={`btn ${readOnly ? "btn-primary" : "btn-success"} mr-0 md:mr-4 w-[128px]`}
                                    onClick={handleOnSaveUpdate}>
                                    {readOnly ? "Modifier" : "Enregistrer"}
                                </button>
                                <button className="btn btn-error w-[128px]"
                                        onClick={handleOnDelete}>Supprimer
                                </button>
                            </div>
                            :
                            <button className="btn btn-primary mt-8"
                            onClick={handleOnAdd}>Ajouter</button>
                        }
                    </div>
                    {showAlert && <Alert message={alertMessage} type={alertType}/>}
                </>


            )}

        </div>
    );
}

export default DefinitionDetailsPage;