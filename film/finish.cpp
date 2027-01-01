#include <algorithm>
#include <cmath>
#include <memory>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <array>
#include <string>
#include <fstream>
#include <png.h>
#include <chrono>
using std::vector;using std::string;using std::min;using std::max;
typedef float Vec __attribute__((ext_vector_type(4)));
typedef unsigned char Pixel __attribute__((ext_vector_type(4)));
static inline Vec make(float r,float g,float b,float a=0){return {r,g,b,a};}
static inline Vec load(Pixel a){return __builtin_convertvector(a,Vec);}
static inline float sat(float x){return min(1.f,max(0.f,x));}
static inline float ease(float x){x=sat(x);return x*x*(3.f-2.f*x);}
static inline float gray(Vec v){return .226f*v[0]+.691f*v[1]+.083f*v[2];}
static inline Vec vw(Vec a,Vec b,float t){return a+t*(b-a);}
static inline Vec lo(Vec a,Vec b){return __builtin_elementwise_min(a,b);}
static inline Vec hi(Vec a,Vec b){return __builtin_elementwise_max(a,b);}
static inline double toc(){using namespace std::chrono;return duration<double>(steady_clock::now().time_since_epoch()).count();}
struct Mat{
 double a[3][3];
 void read(std::istream&is){for(auto &r:a)for(double &v:r)is>>v;}
};
struct Camera{
 double o[3];Mat p,inv;
 void read(std::istream&is){for(auto &v:o)is>>v;p.read(is);inv.read(is);}
};
static float zlookup[65536];static int W,H,N;
static string scene,dir;
static bool need_depth=true;
static void fail(const string &msg){fprintf(stderr,"ERROR %s\n",msg.c_str());exit(2);}
static void read_png(string p,void* dst,bool depth){
    FILE* f=fopen(p.c_str(),"rb");if(!f)fail(p);
    auto png=png_create_read_struct(PNG_LIBPNG_VER_STRING,nullptr,nullptr,nullptr);
    auto inf=png_create_info_struct(png);
    if(setjmp(png_jmpbuf(png)))fail(p);
    png_init_io(png,f);png_read_info(png,inf);
    if(png_get_image_width(png,inf)!=W||png_get_image_height(png,inf)!=H)fail("invalid size "+p);
    if(depth){
        if(png_get_bit_depth(png,inf)!=16||png_get_channels(png,inf)!=1)fail("invalid depth "+p);
        png_set_swap(png);
    }else{
        if(png_get_bit_depth(png,inf)!=8||png_get_channels(png,inf)!=3)fail("invalid color "+p);
        png_set_filler(png,0xff,PNG_FILLER_AFTER);
    }
    png_read_update_info(png,inf);
    vector<png_bytep> rows(H);for(int i=0;i<H;i++)rows[i]=(png_bytep)dst+i*W*(depth?2:4);
    png_read_image(png,rows.data());png_read_end(png,nullptr);png_destroy_read_struct(&png,&inf,nullptr);
    fclose(f);
}
struct Frame{
    int index;Camera cam,ship;vector<Pixel> pixels;vector<uint16_t> depth;
    Frame(int i,Camera c,Camera other):index(i),cam(c),ship(other),pixels(W*H),depth(W*H){
        char fname[24];snprintf(fname,sizeof(fname),"%04d.png",index);
        read_png(dir+"/rgb_"+fname,pixels.data(),false);if(need_depth)read_png(dir+"/z_"+fname,depth.data(),true);
    }
};
struct Transfer{
    const Pixel* px;const uint16_t* z;
    float weight;Vec ax,ay,c,d;
    Transfer(const Frame& cur,const Frame& src,bool ship=false){
        const Camera& a=ship?cur.ship:cur.cam; const Camera& b=ship?src.ship:src.cam;
        px=src.pixels.data();z=src.depth.data();
        int span=abs(src.index-cur.index);
        weight=std::exp(-.081f*(span*span-1));
        double m[3][4]={};
        for(int i=0;i<3;i++)for(int j=0;j<3;j++){
            double scale=b.p.a[i][j];
            for(int k=0;k<3;k++)m[i][k]+=scale*a.inv.a[j][k];
            m[i][3]+=scale*(a.o[j]-b.o[j]);
        }
        auto at=[&](int col){return make(m[0][col],m[1][col],m[2][col]);};
        ax=at(0);ay=at(1);c=at(2)+.5f*(ax+ay);d=at(3);
    }
};
static inline Vec bilerp(const Pixel* q,float x,float y){
    return vw(vw(load(q[0]),load(q[1]),x),vw(load(q[W]),load(q[W+1]),x),y);
}
static inline void resolve(const Frame &current,const vector<Transfer>&refs,const vector<Transfer>&hull,vector<Vec>&out,float strength){
    auto *rgb=current.pixels.data();auto *z0=current.depth.data();
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;++y){
        for(int x=0;x<W;++x){
            int ix=y*W+x;
            const Vec ref=load(rgb[ix]);
            if(x<1||x>=W-1||y<1||y>=H-1||refs.empty()){out[ix]=ref;continue;}
            const Vec Wc=load(rgb[ix-1]),Ec=load(rgb[ix+1]),Nc=load(rgb[ix-W]),Sc=load(rgb[ix+W]);
            const Vec u=lo(ref,lo(lo(Wc,Ec),lo(Nc,Sc)));
            const Vec v=hi(ref,hi(hi(Wc,Ec),hi(Nc,Sc)));
            const float contrast=gray(v-u);
            const Vec low=u-11.7f, high=v+11.7f;
            const float flat=1.f/(21.f+.21f*contrast);
            const float z=zlookup[z0[ix]];
            float w=1.04f;
            Vec agg=ref*w;
            const auto& design=(z<7.24f&&!hull.empty())?hull:refs;
            for(auto &tr:design){
                Vec k=(tr.ax*float(x)+tr.ay*float(y)+tr.c)*z+tr.d;
                if(k[2]<=.03f)continue;
                float inv=1.f/k[2];
                float xf=k[0]*inv-.5f,yf=k[1]*inv-.5f;
                if(xf<0||yf<0||xf>=W-1||yf>=H-1)continue;
                int xx=int(xf),yy=int(yf),i=yy*W+xx;
                float tx=xf-xx,ty=yf-yy;
                int q=i+(tx>.5f)+(ty>.5f)*W;
                float tz=zlookup[tr.z[q]];
                float dz=abs(k[2]-tz)*inv;
                float tol=(z<5.f?.024f:.0135f);
                if(z>50000&&tz>50000)dz=0;
                if(dz>tol*2.1f)continue;
                Vec cand=bilerp(tr.px+i,tx,ty);
                Vec diff=cand-ref;
                float l=gray(diff),chroma=abs(diff[0]-diff[2]);
                float e=(abs(l)+.242f*chroma+.11f*abs(diff[1]-diff[0]))*flat;
                // Reject occlusion and colour disagreement. No history is carried across cuts.
                float sim=1.f/(1.f+e*e*e*e*1.69f);
                float qz=dz/tol;
                float confidence=sim*tr.weight*strength/(1.f+qz*qz*1.355f);
                Vec limited=hi(low,lo(cand,high));
                agg+=limited*confidence;w+=confidence;
            }
            out[ix]=agg/w;
        }
    }
}
// Film response in display space after AgX. Spatial bloom follows bright areas of
// the rendered frame, with smooth falloff on either side of a hard highlight.
static inline void blur(vector<Vec>&im,int width,int height,int r){
    vector<Vec> temp(width*height);float f=1.f/(2*r+1);
    for(int y=0;y<height;y++){
        const Vec* line=im.data()+width*y;Vec s=0;
        for(int x=-r;x<=r;x++)s+=line[max(0,x)];
        for(int x=0;x<width;x++){
            temp[x+y*width]=s*f;
            s+=line[min(width-1,x+r+1)]-line[max(0,x-r)];
        }
    }
    for(int x=0;x<width;x++){
        Vec s=0;
        for(int y=-r;y<=r;y++)s+=temp[x+max(0,y)*width];
        for(int y=0;y<height;y++){
            im[x+y*width]=s*f;
            s+=temp[x+min(height-1,y+r+1)*width]-temp[x+max(0,y-r)*width];
        }
    }
}
static inline Vec fetch(const vector<Vec>&img,int width,int height,float x,float y){
    float X=max(0.f,min(float(width-1),x)),Y=max(0.f,min(float(height-1),y));
    int x0=int(X),y0=int(Y),x1=min(x0+1,width-1),y1=min(y0+1,height-1);
    return vw(vw(img[y0*width+x0],img[y0*width+x1],X-x0),vw(img[y1*width+x0],img[y1*width+x1],X-x0),Y-y0);
}
static inline float roll(float x){
    if(x<12.f)return 2.1f+9.9f*max(0.f,x)/12.f;
    if(x<231.f)return x;
    return 231.f+24.f*(x-231.f)/(x-207.f);
}
static inline float randn(uint32_t&v){
    v=v*747796405u+2891336453u;uint32_t t=((v>>((v>>28)+4))^v)*277803737u;
    return float((t>>22)^t)*(1.f/4294967296.f)-.5f;
}
static void grade(const vector<Vec>&a, vector<uint16_t>&dest,int index,float level,float acuity,float glow,float grain){
    int div=4,nw=W/div,nh=H/div;
    vector<Vec> low(nw*nh),wide(nw*nh);
    for(int y=0;y<nh;y++)for(int x=0;x<nw;x++){
        Vec q=0;float peak=0;
        for(int j=0;j<div;j++)for(int i=0;i<div;i++){
            Vec b=a[(x*div+i)+(j+y*div)*W];q+=b;
            float value=sat((gray(b)-135.f)*.00921f);
            peak+=value*value;
        }
        q*=1.f/(div*div);q.w=peak/(div*div);
        low[x+y*nw]=q;
    }
    int rb=max(1,int(nw*.0054f)),r2=max(1,int(nw*.019f));
    blur(low,nw,nh,rb);blur(low,nw,nh,rb);
    wide=low;blur(wide,nw,nh,r2);blur(wide,nw,nh,r2);blur(wide,nw,nh,r2);
    const float fill=(scene=="linen")?(getenv("FILL")?float(atof(getenv("FILL"))):.835f):0.f;
    vector<Vec> veil;
    if(fill>0){
        veil=wide;int window=max(5,int(nw*.054f));
        blur(veil,nw,nh,window);blur(veil,nw,nh,window);blur(veil,nw,nh,window);
    }
    const float progress=(index-1.f)/max(1,N-1);
    const float evening=(scene=="bay")?ease((progress-.28f)*1.93f):0.f;
    // Lamplight on the dark shore. Two small scatter radii approximate the lens
    // spread of bright, warm practicals. The matte comes from the rendered pixels.
    const float glint=(scene=="bay")?ease((progress-.465f)*4.23f)*(getenv("LAMPS")?float(atof(getenv("LAMPS"))):1.f):0.f;
    vector<Vec>hot,air;
    int w2=W/2,h2=H/2;
    if(glint>0.f){
        hot.assign(w2*h2,make(0,0,0));
        for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){
            float emit=0;
            for(int j=0;j<2;j++)for(int i=0;i<2;i++){
                auto v=a[(2*y+j)*W+x*2+i];
                float excess=v[0]-.28f*v[1]-.72f*v[2];
                float core=ease((excess-20.f)/87.f)*ease((v[0]-93.f)/124.f);
                emit+=core*(.31f+.69f*sat((v[0]-88.f)*.0064f));
            }
            hot[x+w2*y]=make(emit*.25f,0,0);
        }
        int lens=max(1,int(roundf(W*.0009f))),atmos=max(2,int(roundf(W*.00305f)));
        blur(hot,w2,h2,lens);blur(hot,w2,h2,lens);
        air=hot;blur(air,w2,h2,atmos);blur(air,w2,h2,atmos);blur(air,w2,h2,atmos);
    }
    float fade=1.f;
    if(scene=="bay"){
        // A small linear component keeps the penultimate exposure above
        // the 8-bit AVC black floor without changing the cut length.
        const float tail=std::min(1.f,(N-index)/14.f);
        fade=.75f*ease(tail)+.25f*tail;
    }
    float gain=scene=="deck"?1.025f+.055f*(1.f-ease(progress*1.55f)):scene=="garden"?1.005f:scene=="linen"?1.058f:scene=="stairs"?.997f:scene=="bay"?1.006f+evening*.073f:1.006f;
    float pedestal=scene=="linen"?3.4f:scene=="deck"?1.4f:0.7f;
    float detail=scene=="bay"?.27f:scene=="bells"?.33f:.275f;
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++){
        uint32_t seed=14103u+26749u*index+327139u*y;
        const float yp=(y+.5f)/H*2-1;float yy=(y+.5f)/div-.5f;
        for(int x=0;x<W;x++){
            int p=y*W+x;
            Vec ref=a[p],v=ref;
            if(x>0&&x<W-1&&y>0&&y<H-1){
                Vec halo=ref-(a[p-1]+a[p+1]+a[p-W]+a[p+W])*.25f;
                v+=min(1.f,acuity)*(detail*halo/(1.f+abs(gray(halo))*.018f));
            }
            float xx=(x+.5f)/div-.5f;
            Vec local=fetch(low,nw,nh,xx,yy),broad=fetch(wide,nw,nh,xx,yy);
            float Y=gray(v);float l=sat(Y/255.f),vx=(x+.5f)/W*2-1;
            float radial=(.68f*vx*vx+.32f*yp*yp);
            float burn=1.f-.096f*radial*radial-.012f*radial;
            // Open the toe a little on the shaded lane. Fine luminance detail survives the shoulder.
            float clar=.036f*(Y-gray(local))+.022f*(Y-gray(broad));
            float shoulder=1.f-ease((l-.78f)*5.f);
            float shape=(l-.335f)*(1.f-l)*21.f + 4.4f*(1-l);
            float lift=pedestal*(1-l)+shape+3.7f*l*shoulder;
            Vec c=(v-Y)*(1.052f-.07f*evening)+Y+clar+lift;
            // Compress only the toe in the deeply shaded lane. Match the direction of sky spill
            // to the position of the visible bright opening, even as the camera walks underneath.
            if(fill>0.f){
                float contrast=10.43f*ease(l*8.4f)*(1.f-ease((l-.10f)*2.92f));
                float flare=fetch(veil,nw,nh,xx,yy).w*19.8f*(1.f-l);
                c+=fill*(make(.938f,.987f,1.015f)*contrast+make(1.f,.95f,.844f)*flare);
            }
            c*=gain*burn;
            float lowtone=1-ease(l*2.245f);
            c+=make(-.46f,1.96f,4.86f)*(lowtone*(1-.81f*evening));
            c+=make(2.26f,.67f,-.74f)*(ease((l-.35f)*2.4f)*(1-evening));
            c+=make(1.15f,1.04f,.95f)*((local.w*16.f+broad.w*11.8f)*glow*(1-l*.69f));
            if(glint>0.f){
                float fx=(x+.5f)*.5f-.5f,fy=(y+.5f)*.5f-.5f;
                float energy=89.f*fetch(hot,w2,h2,fx,fy).x+125.f*fetch(air,w2,h2,fx,fy).x;
                c+=make(1.f,.443f,.139f)*(glint*energy*(1.-l*.77f));
            }
            c=make(roll(c.x),roll(c.y),roll(c.z));
            c=vw(ref,c,level);
            float noise=(randn(seed)+randn(seed)+randn(seed))*(1.24f+1.42f*l*(1.f-l))*grain;
            c=(c+noise)*(257.f*fade);
            dest[3*p]=uint16_t(min(65535.f,max(0.f,c[0]+.5f)));
            dest[3*p+1]=uint16_t(min(65535.f,max(0.f,c[1]+.5f)));
            dest[3*p+2]=uint16_t(min(65535.f,max(0.f,c[2]+.5f)));
        }
    }
}
static float opt(const char*key,float fallback){return getenv(key)?atof(getenv(key)):fallback;}
int main(int argc,char**argv){
    if(argc<5)fail("folder start end radius [firstavailable lastavailable]");
    dir=argv[1];std::ifstream source(dir+"/optics");
    if(!(source>>W>>H>>N>>scene))fail("optics");
    int start=atoi(argv[2]),end=atoi(argv[3]),radius=atoi(argv[4]);
    need_depth=(radius!=0);
    int first=argc>=7?atoi(argv[5]):1,last=argc>=7?atoi(argv[6]):N;
    float level=opt("GRADE",1),acuity=opt("DETAIL",1),glow=opt("GLOW",1),grain=opt("GRAIN",.88),strength=opt("TAA",.896);
    if(W<8||W>8200||H<8||H>8200||start<1||end>N||first>start||last<end)fail("frame bounds");
    vector<Camera>cams(N+1),other(N+1);
    for(int i=1;i<=N;i++){cams[i].read(source);other[i].read(source);}
    if(!source)fail("camera read");
    for(int i=0;i<65536;i++)zlookup[i]=std::exp2(i*(20.f/65535.f)-4.f);
    vector<std::unique_ptr<Frame>> cache(N+1);
    vector<Vec> filtered(W*H);
    vector<uint16_t>dest(W*H*3);
    double startTime=toc();
    for(int n=start;n<=end;n++){
        double t0=toc();int l=max(first,n-radius),h=min(last,n+radius);
        if(l>first)cache[l-1].reset();
        for(int j=l;j<=h;j++)if(!cache[j])cache[j]=std::make_unique<Frame>(j,cams[j],other[j]);
        vector<Transfer> refs,hull;
        for(int j=l;j<=h;j++)if(j!=n)refs.emplace_back(*cache[n],*cache[j]);
        if(scene=="deck")for(int j=l;j<=h;j++)if(j!=n)hull.emplace_back(*cache[n],*cache[j],true);
        double t1=toc();
        resolve(*cache[n],refs,hull,filtered,strength);
        double t2=toc();
        grade(filtered,dest,n,level,acuity,glow,grain);
        double t3=toc();
        auto sent=fwrite(dest.data(),sizeof(uint16_t),dest.size(),stdout);if(sent!=dest.size())fail("write");
        if(n==start||n==end||n%6==0)fprintf(stderr,"PASS %s %d/%d  %.2fs load %.2fs filter %.2fs grade %.2fs output %.2fs total\n",scene.c_str(),n,end,t1-t0,t2-t1,t3-t2,toc()-t3,toc()-startTime);
    }
    return 0;
}
