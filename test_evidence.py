import io
import zipfile
import unittest
import pymupdf
import docx
from evidence import suggest, extract


class EvidenceCases(unittest.TestCase):
    def test_import(self):
        lines = ['Education: CSE','Experience: Analyst','Certifications: Test','Projects: Python','Skills: SQL']
        out = io.BytesIO()
        document = docx.Document()
        for line in lines:
            document.add_paragraph(line)
        document.save(out)
        with pymupdf.open() as pdf:
            pdf.new_page().insert_text((40,40),'\n'.join(lines))
            for data,suffix in [(pdf.tobytes(),'.pdf'),(out.getvalue(),'.docx')]:
                draft = extract(data,suffix)
                self.assertEqual(draft['education'],'CSE')
                self.assertEqual(draft['experience'],'Analyst')
                self.assertEqual(draft['certifications'],'Test')
                self.assertEqual(draft['projects'],'Python')
                self.assertIn('SQL',draft['text'])

    def test_reject(self):
        for blob in (b'',b'%PDF-corrupt',b'x'*(5*1024**2+1)):
            with self.assertRaises(ValueError):
                extract(blob,'.pdf')
        doc = io.BytesIO()
        docx.Document().save(doc)
        with zipfile.ZipFile(doc,'a') as f:
            f.writestr('../escape','forbidden')
        with self.assertRaises(ValueError):
            extract(doc.getvalue(),'.docx')

    def test_equivalence(self):
        self.assertEqual(suggest('ReactJS, React.js')['exact'],['React'])
        self.assertEqual(suggest('React Native')['exact'],['React Native'])
        self.assertNotIn('Java',suggest('JavaScript')['exact'])
        self.assertNotIn('Python',suggest('No experience in Python')['exact'])
