import {motion} from "framer-motion";
import trainImg from "../../assets/images/train-long-long.png";
import railwayImg from "../../assets/images/railway-filled.png";

export default function TrainLoader({message = 'Veuillez patienter...'}: { message?: string }) {
    const trainVariants = {
        animated: {
            x: ['-150%', '150%'],
            transition: {
                duration: 5,
                ease: 'circIn',
                repeat: Infinity,
                repeatType: 'loop',
            },
        },
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
            <div className="bg-white rounded-xl py-6 shadow-xl w-48 h-32 flex flex-col items-center">
                {/* Container for the train animation */}
                <div className="relative w-38 h-24 overflow-hidden flex items-center justify-center">
                    <div className="flex items-center justify-center mt-[20px] overflow-hidden">
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1"
                        />
                        {/*<img src={railwayImg}*/}
                        {/*     alt="railway"*/}
                        {/*     className="mt-[22px] w-8 h-2 ml-[-10px]"*/}
                        {/*/>*/}
                        {/*<img src={railwayImg}*/}
                        {/*     alt="railway"*/}
                        {/*     className="mt-[22px] w-8 h-2 ml-[-10px]"*/}
                        {/*/>*/}
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[26px] w-8 h-1 ml-[-10px]"
                        />



                    </div>

                    <motion.img
                        src={trainImg}
                        alt="Moving Train"
                        className="absolute bottom-[12px] w-20 h-4"
                        variants={trainVariants}
                        animate="animated"
                        style={{originX: 0.5}}
                    />
                </div>

                {/* Loading text beneath the train */}
                <p className="mt-1 text-gray-700 font-medium text-center text-sm">
                    {message}
                </p>
            </div>
        </div>
    );
}