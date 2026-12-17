import {createContext, type ReactNode, useContext} from "react";
import type {DefinitionsContextType, Objet} from "../types/definitions.tsx";
import api from "../services/apiClient.tsx";

const DefinitionsContext = createContext<DefinitionsContextType | undefined>(undefined);

export function DefinitionsContextProvider({children}: { children: ReactNode }) {

    const getDefinitions = async () => {
        // This function will fetch definitions from the API
        // For now, we can return a placeholder or an empty array
        const res = await api.get('/definitions');
        if (res.statusText === 'OK') {
            return res.data as Objet[];
        }
        return [];
    }

    const getDefinitionDetails = async (objectName: string) => {
        // This function will fetch details of a specific definition by object name
        const res = await api.get(`/definitions/${objectName}/details`);
        if (res.statusText === 'OK') {
            return res.data as Objet;
        }
        throw new Error("Failed to fetch definition details");
    }

    const getObjectImages = async (objectName: string) => {
        const res = await api.get(`/definitions/${objectName}/images`);

        if (res.statusText === 'OK') {
            return res.data as { images: string[] }; // Assuming the API returns an array of image URLs
        }
        return {images: [] as string[]};
    }

    const getImage = async (objectName: string, imageName: string) => {
        try {
            const res = await api.get(`/definitions/${objectName}/images/${imageName}`, {responseType: 'blob'});

            if (res.status === 200) {
                // Create a blob URL that the browser can use in <img> tags
                return URL.createObjectURL(res.data);
            }
            return null;
        } catch
            (error) {
            console.error("Error fetching image:", error);
            return null;
        }
    }

    const deleteDefinition = async (objectName: string) => {
        const res = await api.delete(`/definitions/${objectName}`);
        return res.statusText === 'OK';
    }

    const updateDefinition = async (objectName: string, definitionData) => {
        const res = await api.put(`/definitions/${objectName}`, definitionData);
        if (res.statusText === 'OK') {
            return res.data as Objet;
        }
        throw new Error("Failed to update definition");
    }

    const addDefinition = async (definitionData) => {
        const res = await api.post('/definitions', definitionData);
        if (res.statusText === 'Created') {
            return res.data as Objet;
        }
        throw new Error("Failed to add definition");
    }

    const addMultipleDefinitions = async (file:File) => {
        const formData = new FormData();
        formData.append('file', file);

        const res = await api.post('/definitions/upload-csv', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });

        if (res.status === 200) {
            return res.data as Objet[];
        }
        throw new Error("Failed to add multiple definitions");
    }

    return (
        <DefinitionsContext.Provider
            value={{getDefinitions,
                getDefinitionDetails,
                getObjectImages,
                getImage,
                deleteDefinition,
                updateDefinition,
                addDefinition,
                addMultipleDefinitions}}>
            {children}
        </DefinitionsContext.Provider>
    )
}


export function useDefinitions() {
    const context = useContext(DefinitionsContext);
    if (!context) {
        throw new Error("useDefinitionsContext must be used within a DefinitionsContextProvider");
    }
    return context;
}