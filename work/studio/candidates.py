from place import *
import hashlib,shutil,sys
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
    approved=rows('release')
    old=(rb/'Source/Dynamics.luau').read_text('utf-8')
    current=(p/'Dynamics.luau').read_text('utf-8')
    assert 'ReboundsLimited' in current
    assert digest(old.encode())==approved['source']['Dynamics.luau']
    for v,name in [('local','LocalRun29'),('portable','LocalRun30')]:
        source=rb/approved[v]['filename']
        file=source.read_bytes()
        assert digest(file)==approved[v]['sha256']
        before=html.escape(old,quote=False).replace('\n','\r\n').encode()
        after=html.escape(current,quote=False).replace('\n','\r\n').encode()
        assert file.count(before)==1
        final=file.replace(before,after)
        start=final.index(b'<Item class="ReplicatedStorage"')
        i=final.index(b'</Properties>',start)+len(b'</Properties>')
        marker=b'<Item class="Folder" referent="RBX0000000000000000000000000A165888"><Properties><string name="Name">SilentTest</string></Properties></Item>'
        assert b'RBX0000000000000000000000000A165888' not in final
        qa=final[:i]+marker+final[i:]
        assert qa.replace(marker,b'')==final
        review=p/(name+'.rbxlx')
        if 'finish' in sys.argv:
            assert (p/(name+'Test.rbxlx')).read_bytes()==qa
            assert (p/(name+'Final.rbxlx')).read_bytes()==final
            assert not Path(str(source)+'.lock').exists()
            source.write_bytes(final)
        else:
            assert not Path(str(review)+'.lock').exists()
            review.write_bytes(qa)
            (p/(name+'Test.rbxlx')).write_bytes(qa)
            (p/(name+'Final.rbxlx')).write_bytes(final)
        print(v,name,len(final),digest(final))
if __name__=='__main__':main()
