import type {User} from "./auth.tsx";
import type {Progress} from "./learning.tsx";

export interface Metier {
    id: number;
    name: string;
}

export type AdminActionsType = {
    addMetier: (metier: string) => Promise<Metier>;
    // getMetiers: () => Promise<Metier[]>;
    deleteMetier: (metier: string) => Promise<Metier>;
    metiers: Metier[];
    getUsers: () => Promise<User[]>;
    updateUserMetier: (userId: number, metier: string) => Promise<User>;
    updateUserRole: (userId: number, role: User['role']) => Promise<User>;
    getUsersProgress: () => Promise<UsersProgress[]>;
    getUserModuleAssignments: (userId: number, moduleId: number) => Promise<File[]>;
    getUserModuleAssignment: (userId: number, moduleId: number, filename: string) => Promise<string>;
    postValidation: (userId: number, moduleId: number) => Promise<Progress>;
    postModuleMetier: (moduleId: number, metierId: number) => Promise<void>;
    deleteModuleMetier: (moduleId: number, metierId: number) => Promise<void>;
    postModulePrerequisite: (moduleId: number, prerequisiteId: number) => Promise<void>;
    deleteModulePrerequisite: (moduleId: number, prerequisiteId: number) => Promise<void>;
    updateModuleMetadata: (moduleId: number, metadata: any) => Promise<void>;
    deleteModule: (moduleId: number) => Promise<void>;
    createModule: (moduleData: any) => Promise<void>;
    refuseAssignment: (moduleId: number, userId: number) => Promise<Progress>;
    deleteAssignment: (moduleId: number, userId: number) => Promise<void>;
}

export interface UsersProgress {
    first: string;
    last: string;
    user_id: number;
    module_id: number;
    module_name: string;
    status: Progress['status'];
    validator_first?: string;
    validator_last?: string;
    date_of_validation?: string;
}

export interface MyFile {
    filename: string;
    file_path: string;
    file_size: number;
    modified_at: number;
}