import React from 'react';
import {Link} from "react-router-dom";

function Breadcrumbs({links}) {
    return (
        <div className="breadcrumbs text-sm">
            <ul>
                {links.map((link, index) => (
                    <li key={index}>
                        {link.url ? <Link to={link.url}>{link.label}</Link> : link.label}                    </li>
                ))}
            </ul>
        </div>)
}

export default Breadcrumbs;