function FileRow({file, url}: { file: string; url: string }) {
    const fileType = file.split('.').pop()?.toLowerCase();
    console.log(file);
    console.log(url);
    console.log(fileType);
    return (
        <li
            className="flex flex-row flex-wrap items-center justify-between p-2 border-b border-gray-200 ">
            <a href={url}
               target="_blank"
               rel="noopener noreferrer"
               className="btn btn-link text-xs font-bold no-underline hover:underline md:text-sm">{file}</a>
                <a href={url}
                   download={file}
                   className="btn btn-ghost text-primary justify-end ml-auto">Télécharger</a>

        </li>
    );

}

export default FileRow;