import React from 'react';
import { FileText } from 'lucide-react';

const SourceCard = ({ citation }) => {
  const filename = citation.source.split(/[\\/]/).pop();

  return (
    <div className="source-pill" title={citation.snippet}>
      <FileText size={12} />
      <span>{citation.doc_id}</span>
    </div>
  );
};

export default SourceCard;
