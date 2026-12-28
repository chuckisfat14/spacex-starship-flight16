-- Expand the lossless transport layout to ordinary Portable mesh records.
local function geometry(raw)
    if B.readu16(raw,0)~=0 then return raw end
    assert(B.readstring(raw,2,2)=="V3","Unknown geometry layout")
    local out=B.create(B.len(raw)-4)
    B.copy(out,0,raw,4,8)
    local off=8
    local function vectors(n,count)
        local plane=off+4
        local stride=count*4
        for c=0,count-1 do
            local a=plane+c*4*n
            for i=0,n-1 do
                local j=a+i
                B.writeu32(out,off+i*stride+c*4,B.readu8(raw,j)+256*B.readu8(raw,j+n)
                    +65536*B.readu8(raw,j+2*n)+16777216*B.readu8(raw,j+3*n))
            end
        end
        off+=n*stride
    end
    vectors(B.readu16(out,0),3)
    vectors(B.readu16(out,2),3)
    vectors(B.readu16(out,4),2)
    local corners=B.readu16(out,6)*3
    assert(off+corners*6==B.len(out),"Truncated geometry")
    for c=0,2 do
        local a=off+4+c*2*corners
        local val=0
        for i=0,corners-1 do
            val=bit32.band(val+B.readu8(raw,a+i)+256*B.readu8(raw,a+i+corners),65535)
            B.writeu16(out,off+i*6+c*2,val)
        end
    end
    return out
end

-- Reassemble RGB from three decorrelated byte streams. No color conversion
-- or resolution change. Only some maps use inter-pixel prediction.
local function rgbPlanes(src,dest,n,mode)
    local r,g,b=0,0,0
    for i=0,n-1 do
        local k=i+5
        if mode==5 then
            r=B.readu8(src,k)
            g=B.readu8(src,k+n)
            b=B.readu8(src,k+2*n)
        else
            r=bit32.band(r+B.readu8(src,k),255)
            g=bit32.band(g+B.readu8(src,k+n),255)
            b=bit32.band(b+B.readu8(src,k+2*n),255)
        end
        local pixel=bit32.band(r+g,255)+g*256+65536*bit32.band(b+g,255)
        B.writeu32(dest,i*4,4278190080+pixel)
    end
end
