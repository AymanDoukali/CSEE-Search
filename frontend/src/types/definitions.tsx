export interface Objet {
    id: number;
    objet: string;
    definition: string;
    dossier: boolean;
    photos: string[]; // Array of photo URLs or paths
    mots_cles: string[]; // Array of keywords associated with the object
    in_refs: string[];
    pt_refs: string[];
    principes: string[];
}

export interface DefinitionsContextType {
    getDefinitions: () => Promise<[Objet] | Objet[]>;
    getDefinitionDetails: (objectName: string) => Promise<Objet>;
    getObjectImages: (objectName: string) => Promise<{ images: string[] }>;
    getImage: (objectName: string, imageName: string) => Promise<string | null>;
    deleteDefinition: (objectName: string) => Promise<boolean>;
    updateDefinition: (objectName: string, definitionData: Objet) => Promise<Objet>;
    addDefinition: (definitionData: Objet) => Promise<Objet>;
    addMultipleDefinitions: (file: File) => Promise<Objet[]>;
}