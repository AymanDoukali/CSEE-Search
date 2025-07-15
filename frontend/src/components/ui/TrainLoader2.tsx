import {motion} from "framer-motion";
import trainImg from "../../assets/images/train-without-rail.png";
import railwayImg from "../../assets/images/railway-filled.png";

export default function TrainLoader() {
    const trainVariants = {
        animated: {
            x: ['-100%', '400%'],
            transition: {
                duration: 4,
                ease: 'easeInOut',
                repeat: Infinity,
                repeatType: 'loop',
            },
        },
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
            <div className="bg-white rounded-xl py-6 shadow-xl w-48 h-32 flex flex-col items-center">
                {/* Container for the train animation */}
                <div className="relative w-full h-24 overflow-hidden">
                    <div className="relative flex items-center justify-center mt-[20px]">
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />
                        <img src={railwayImg}
                             alt="railway"
                             className="mt-[22px] w-8 h-2 ml-[-10px]"
                        />



                    </div>

                    <motion.img
                        src={trainImg}
                        alt="Moving Train"
                        className="absolute bottom-[20px] w-12 h-6"
                        variants={trainVariants}
                        animate="animated"
                        style={{originX: 0.5}}
                    />
                </div>

                {/* Loading text beneath the train */}
                <p className="mt-1 text-gray-700 font-medium text-center text-sm">
                    Loading, please wait...
                </p>
            </div>
        </div>
    );
}