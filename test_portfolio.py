"""Run python -B test_portfolio.py to check the build without contacting any services."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from copy import deepcopy
from unittest import TestCase, main
import json
from refresh import ROOT, AUTHOR, read, fetch_provider, update_pages
from portfolio import link

class Check(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/'docs'
        copytree(ROOT,self.root)
        copytree(ROOT.parent/'content',self.root.parent/'content')
        self.base = read(self.root/'scholar.json')

    def text(self,page):
        return (self.root/(page+'.html')).read_text('utf-8')

    def edit(self,name,data):
        (self.root.parent/'content'/(name+'.json')).write_text(json.dumps(data),'utf-8')

    def test_repeated_build(self):
        for _ in range(2):
            update_pages(deepcopy(self.base),self.root)
            self.assertEqual(read(self.root/'scholar.json'),self.base)
            for path in ROOT.glob('*.html'):
                self.assertEqual(path.read_text('utf-8'),self.text(path.stem))

    def test_updates(self):
        items = [dict(citation_id=AUTHOR+':'+w['id'],title=w['title'],year=w['year']) for w in self.base['works']]
        for uid,title,venue in [
            ('A','Test condensates & dynamics','Conference abstracts'),
            ('B','Test condensates & dynamics','Conference abstracts'),
            ('C','Test paper','Example journal'),
            ('D','Test preprint','bioRxiv'),
            ('E','Author Correction: Test data','Example journal'),
            ('F',items[0]['title'].upper(),'Example journal')]:
            items.append(dict(citation_id=AUTHOR+':'+uid,title=title,publication=venue,year=2026))
        def fixture(offset):
            self.assertEqual(offset,0)
            return dict(search_parameters={'author_id':AUTHOR},author={'name':'Shivam Pandit'},
                        articles=items,cited_by={'table':[{'citations':{'all':52}},{'h_index':{'all':3}}]})
        data = fetch_provider(fixture)
        data['date']='2027-01-04'
        update_pages(data,self.root)
        for name in ('index','publications','news'):
            page = self.text(name)
            for title in ('Test condensates &amp; dynamics','Test paper','Test preprint'):
                self.assertEqual(page.count(title),1)
            self.assertNotIn('Correction:', page)
            self.assertNotIn(items[-1]['title'],page)
            if name!='news':
                for k,v in [('citations',52),('index',3),('records',len(items))]:
                    self.assertIn(f'data-metric="{k}">{v}<',page)
        pub=self.text('publications')
        for tag,title in [('ABSTRACTS','Test condensates'),('PREPRINTS','Test preprint'),('ADDITIONS','Test paper')]:
            self.assertIn(title,pub.split(tag+'-START')[1].split(tag+'-END')[0])
        data=fetch_provider(fixture)
        data['date']='2027-01-09'
        data['works'][-4]['id']='changed'
        update_pages(data,self.root)
        self.assertEqual(self.text('news').count('datetime="2027-01-04"'),3)
        update_pages(read(self.root/'scholar.json'),self.root)
        self.assertEqual(self.text('news').count('datetime="2027-01-04"'),3)
        self.assertNotIn('datetime="2027-01-09"',self.text('news'))

    def test_forms(self):
        self.edit('updates',[dict(title=kind+' example',kind=kind,summary='A <test> & example',date='2027-01-01',
                      url='https://www.linkedin.com/') for kind in ['Conference','Certification','Achievement','LinkedIn']])
        self.edit('photos',[])
        (self.root/'uploads/new cv.pdf').write_bytes(b'%PDF-test')
        self.edit('cv',{'file':'/uploads/new cv.pdf'})
        update_pages(self.base,self.root)
        self.assertIn('Certification example',self.text('awards'))
        self.assertIn('Achievement example',self.text('awards'))
        self.assertIn('Conference example',self.text('conferences'))
        self.assertIn('LinkedIn example',self.text('news'))
        self.assertIn('A &lt;test&gt; &amp; example',self.text('news'))
        self.assertNotIn('gallery.html#awards',self.text('awards'))
        self.assertNotIn('gallery.html#conferences',self.text('conferences'))
        for page in ('index','about','contact'):
            self.assertIn('uploads/new%20cv.pdf',self.text(page))
        for url in ('javascript:alert(1)','//example.com','file:///test','../../test'):
            with self.assertRaises(ValueError):
                link(self.root,url)

    def test_wrong_profile(self):
        with self.assertRaises(ValueError):
            fetch_provider(lambda offset:{'search_parameters':{'author_id':'wrong'}})
        self.assertEqual(self.base,read(self.root/'scholar.json'))

if __name__=='__main__':
    main()
