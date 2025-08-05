import type {Metier} from "./adminActions.tsx";

export interface LearningModule {
    id:number,
    title: string,
    description: string,
    is_restricted: boolean,
    folder_name: string,
    created_at: string,
    updated_at: string,
    metiers: Metier[],
    prerequisites: LearningModule[],
}

export interface assignmentFile {
    id: number;
    user_id: number;
    module_id: number;
    file_path: string;
    submitted_at: string;
}

export interface Progress {
    id: number;
    user_id: number;
    module_id: number;
    status: string;
    submitted_at: string | null;
    validated_by: string | null;
    date_of_validation: string | null;
    started_at: string | null;
}

export interface LearningContextType {
    getModules: () => Promise<LearningModule[]>;
    getAvailableModules: () => Promise<LearningModule[]>;
    getModuleDetails: (moduleID: string) => Promise<LearningModule>;
    getModuleFiles: (moduleID: string) => Promise<string[]>;
    getModuleFile: (moduleID: string, fileName: string) => Promise<string>;
    postAssignmentFiles: (moduleID: string, files: File[]) => Promise<string>;
    getMyProgressOnModule: (moduleID: string) => Promise<Progress | null>;
    postMyProgressOnModule: (moduleID: string, status: string) => Promise<Progress>;
}