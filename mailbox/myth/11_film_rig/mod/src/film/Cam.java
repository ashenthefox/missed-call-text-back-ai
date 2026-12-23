package film;
import com.google.gson.*;
import com.mojang.blaze3d.platform.InputConstants;
import java.io.*; import java.net.*; import java.nio.*; import java.nio.charset.StandardCharsets; import java.util.*; import java.util.concurrent.*; import java.util.concurrent.locks.LockSupport;
import net.minecraft.client.*; import net.minecraft.client.gui.components.AbstractWidget; import net.minecraft.client.gui.screens.Screen; import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.input.*; import net.minecraft.client.player.LocalPlayer; import net.minecraft.client.server.IntegratedServer;
import net.minecraft.commands.*; import net.minecraft.core.registries.BuiltInRegistries; import net.minecraft.network.chat.Component; import net.minecraft.util.Util;
import net.minecraft.world.entity.*; import net.minecraft.world.entity.item.ItemEntity; import net.minecraft.world.inventory.Slot; import net.minecraft.world.item.ItemStack; import net.minecraft.world.phys.Vec3;
import org.lwjgl.openal.*; import org.lwjgl.opengl.*;
import film.mx.*;
public class Cam {
  // ---------- clock
  public static volatile boolean virt=false; static volatile long now=System.nanoTime(); static long off=0; public static double fps=30; static long frame=0;
  static long time(){ return virt?now:System.nanoTime()+off; }
  static boolean hooked=false;
  public static void init(){ new Thread(Cam::listen,"film").start(); }
  static void setVirt(boolean v){ if(!hooked){ now=Util.getNanos(); off=now-System.nanoTime(); Util.timeSource=()->time(); hooked=true; } if(v==virt) return; if(v){ now=System.nanoTime()+off; virt=true; } else { off=now-System.nanoTime(); virt=false; } }
  // ---------- link to the driver script
  static volatile BufferedReader in; static volatile Writer out; static volatile Socket sock;
  static void listen(){ try{ ServerSocket s=new ServerSocket(7777,1,InetAddress.getLoopbackAddress()); while(true){ Socket k=s.accept(); k.setTcpNoDelay(true); synchronized(Cam.class){ in=new BufferedReader(new InputStreamReader(k.getInputStream(),StandardCharsets.UTF_8)); out=new BufferedWriter(new OutputStreamWriter(k.getOutputStream(),StandardCharsets.UTF_8)); sock=k; } } }catch(Exception e){ e.printStackTrace(); } }
  static final Gson G=new GsonBuilder().disableHtmlEscaping().create();
  static final List<String> snd=Collections.synchronizedList(new ArrayList<>()), chat=Collections.synchronizedList(new ArrayList<>());
  public static void sound(String s){ if(sock!=null) snd.add(frame+" "+s); }
  static double r(double v){ return Math.round(v*1000)/1000.0; }
  static JsonArray a(double... v){ JsonArray q=new JsonArray(); for(double x:v) q.add(r(x)); return q; }
  static String id(ItemStack s){ return s.isEmpty()?"":BuiltInRegistries.ITEM.getKey(s.getItem()).getPath(); }
  static JsonObject state(Minecraft mc){
    JsonObject o=new JsonObject(); o.addProperty("f",frame); o.addProperty("w",mc.getWindow().getWidth()); o.addProperty("h",mc.getWindow().getHeight()); o.addProperty("gs",mc.getWindow().getGuiScale()); o.addProperty("rec",rec!=null); o.addProperty("ov",mc.getOverlay()!=null);
    synchronized(snd){ if(!snd.isEmpty()){ JsonArray q=new JsonArray(); for(String s:snd) q.add(s); snd.clear(); o.add("snd",q);} }
    Screen sc=mc.screen; if(sc!=null){ JsonObject s=new JsonObject(); s.addProperty("t",sc.getTitle().getString()); s.addProperty("c",sc.getClass().getSimpleName()); JsonArray b=new JsonArray();
      for(var c:sc.children()) if(c instanceof AbstractWidget w){ JsonArray q=new JsonArray(); q.add(w.getMessage().getString()); q.add(w.getX()); q.add(w.getY()); q.add(w.getWidth()); q.add(w.getHeight()); q.add(w.active); b.add(q);} s.add("b",b);
      if(sc instanceof AbstractContainerScreen<?> cs){ JsonArray q=new JsonArray(); int L=((MxCont)cs).filmLeft(), T=((MxCont)cs).filmTop(); for(Slot sl:cs.getMenu().slots){ JsonArray z=new JsonArray(); z.add(L+sl.x+8); z.add(T+sl.y+8); z.add(id(sl.getItem())); z.add(sl.getItem().getCount()); z.add(sl.getItem().isEmpty()?"":sl.getItem().getHoverName().getString()); if(id(sl.getItem()).equals("enchanted_book")) z.add(""+sl.getItem().get(net.minecraft.core.component.DataComponents.STORED_ENCHANTMENTS)); q.add(z);} s.add("s",q); s.addProperty("carry",id(cs.getMenu().getCarried())); s.addProperty("L",L); s.addProperty("T",T); }
      s.add("m",a(((MxMouse)mc.mouseHandler).filmX()/mc.getWindow().getGuiScale(),((MxMouse)mc.mouseHandler).filmY()/mc.getWindow().getGuiScale())); o.add("scr",s); }
    LocalPlayer p=mc.player; if(p==null||mc.level==null) return o;
    JsonObject m=new JsonObject(); m.add("p",a(p.getX(),p.getY(),p.getZ())); Vec3 v=p.getDeltaMovement(); m.add("v",a(v.x,v.y,v.z)); m.add("r",a(p.getYRot(),p.getXRot())); m.addProperty("hp",r(p.getHealth())); m.addProperty("ab",r(p.getAbsorptionAmount())); m.addProperty("food",p.getFoodData().getFoodLevel()); m.addProperty("g",p.onGround()); m.addProperty("w",p.isInWater()); m.addProperty("fall",r(p.fallDistance)); m.addProperty("fly",p.isFallFlying()); m.addProperty("cd",r(p.getAttackStrengthScale(0))); m.addProperty("slot",p.getInventory().getSelectedSlot()); m.addProperty("use",p.isUsingItem()); m.addProperty("hurt",p.hurtTime); m.addProperty("hc",p.horizontalCollision); m.addProperty("dead",p.isDeadOrDying());
    JsonArray iv=new JsonArray(); for(int i=0;i<41;i++){ ItemStack s=p.getInventory().getItem(i); if(s.isEmpty()) continue; JsonArray z=new JsonArray(); z.add(i); z.add(id(s)); z.add(s.getCount()); z.add(s.getHoverName().getString()); z.add(s.isDamageableItem()?s.getMaxDamage()-s.getDamageValue():-1); iv.add(z);} m.add("inv",iv);
    var hr=mc.hitResult; if(hr!=null){ m.addProperty("hit",hr.getType().name()); if(hr instanceof net.minecraft.world.phys.EntityHitResult eh) m.addProperty("hite",eh.getEntity().getName().getString()); else if(hr instanceof net.minecraft.world.phys.BlockHitResult bh) m.add("hitb",a(bh.getBlockPos().getX(),bh.getBlockPos().getY(),bh.getBlockPos().getZ())); }
    o.add("me",m); o.addProperty("day",mc.level.getDayTime());
    JsonArray es=new JsonArray(); for(Entity e:mc.level.entitiesForRendering()){ if(e==p) continue; double d=e.distanceTo(p); if(d>90) continue; boolean it=e instanceof ItemEntity; if(!(e instanceof LivingEntity)&&!it&&d>24) continue; JsonArray z=new JsonArray(); z.add(e.getId()); z.add(it?"item:"+id(((ItemEntity)e).getItem()):e.getName().getString()); z.add(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath()); z.add(r(e.getX())); z.add(r(e.getY())); z.add(r(e.getZ())); if(e instanceof LivingEntity l){ z.add(r(l.getHealth())); z.add(l.hurtTime); z.add(e.onGround()); z.add(id(l.getMainHandItem())); z.add(r(l.getYRot())); } es.add(z);} o.add("e",es);
    IntegratedServer sv=mc.getSingleplayerServer(); if(sv!=null){ JsonObject q=new JsonObject(); var sb=sv.getScoreboard(); var ob=sb.getObjective("myth"); if(ob!=null) for(var s:sb.listPlayerScores(ob)) if(s.owner().startsWith("#")) q.addProperty(s.owner().substring(1),s.value()); o.add("sc",q); }
    return o;
  }
  static String cmd(Minecraft mc,String c){ var sv=mc.getSingleplayerServer(); if(sv==null) return "no server"; StringBuilder b=new StringBuilder();
    CommandSource cs=new CommandSource(){ public void sendSystemMessage(Component t){ b.append(t.getString()).append("\n"); } public boolean acceptsSuccess(){return true;} public boolean acceptsFailure(){return true;} public boolean shouldInformAdmins(){return false;} };
    try{ sv.submit(()->{ sv.getCommands().performPrefixedCommand(sv.createCommandSourceStack().withSource(cs),c); }).get(20,TimeUnit.SECONDS); }catch(Exception e){ b.append(e); } return b.toString(); }
  static String grid(Minecraft mc,double[] v){ var sv=mc.getSingleplayerServer(); int x0=(int)v[0],y0=(int)v[1],z0=(int)v[2],x1=(int)v[3],y1=(int)v[4],z1=(int)v[5]; try{ return sv.submit(()->{ var lv=sv.overworld(); byte[] b=new byte[(x1-x0+1)*(y1-y0+1)*(z1-z0+1)]; int i=0; var m=new net.minecraft.core.BlockPos.MutableBlockPos();
      for(int x=x0;x<=x1;x++) for(int z=z0;z<=z1;z++) for(int y=y0;y<=y1;y++){ m.set(x,y,z); var s=lv.getBlockState(m); if(s.isAir()){ i++; continue; } var sh=s.getCollisionShape(lv,m); int k=sh.isEmpty()?0:(int)Math.min(31,Math.ceil(sh.max(net.minecraft.core.Direction.Axis.Y)*16)); String n=BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath(); if(!s.getFluidState().isEmpty()) k|=0x20; if(n.contains("lava")||n.contains("fire")&&!n.contains("fire_coral")||n.equals("magma_block")||n.equals("cactus")||n.equals("sweet_berry_bush")||n.equals("cobweb")||n.equals("powder_snow")) k|=0x40; if(n.contains("ladder")||n.contains("vine")||n.endsWith("_door")||n.endsWith("scaffolding")) k|=0x80; b[i++]=(byte)k; }
      var d=new java.util.zip.Deflater(1); d.setInput(b); d.finish(); var os=new ByteArrayOutputStream(); byte[] t=new byte[65536]; while(!d.finished()) os.write(t,0,d.deflate(t)); return Base64.getEncoder().encodeToString(os.toByteArray()); }).get(120,TimeUnit.SECONDS); }catch(Exception e){ return "!"+e; } }
  // ---------- what the driver asked for
  static double ty,tp,vy,vp,om=9; static boolean look=false; static int lent=-1; static double lofy=0,lox=0,loz=0; static double[] lpt=null; static double shake=0;
  static double[] cp0,cp1; static double[] ca0,ca1; public static boolean free=false,noswap=false; static double fovk=0; static boolean cur=false; static double mx,my,mtx,mty,mom=10; static boolean mouse=false; static double hz=0;
  static String[] KN={"up","down","left","right","jump","sneak","sprint","use","attack"};
  static KeyMapping km(Minecraft mc,String k){ Options o=mc.options; return switch(k){ case "up"->o.keyUp; case "down"->o.keyDown; case "left"->o.keyLeft; case "right"->o.keyRight; case "jump"->o.keyJump; case "sneak"->o.keyShift; case "sprint"->o.keySprint; case "use"->o.keyUse; case "attack"->o.keyAttack; case "inv"->o.keyInventory; case "drop"->o.keyDrop; case "swap"->o.keySwapOffhand; case "chat"->o.keyChat; default->throw new RuntimeException(k); }; }
  static double d(JsonObject o,String k,double z){ return o.has(k)&&!o.get(k).isJsonNull()?o.get(k).getAsDouble():z; }
  static double[] arr(JsonElement e){ JsonArray q=e.getAsJsonArray(); double[] v=new double[q.size()]; for(int i=0;i<v.length;i++) v[i]=q.get(i).getAsDouble(); return v; }
  static void btn(Minecraft mc,int b,int act,int mod){ ((MxMouse)mc.mouseHandler).filmButton(mc.getWindow().handle(),new MouseButtonInfo(b,mod),act); }
  /** returns true when the driver says go on */
  static boolean handle(Minecraft mc,JsonObject o) throws IOException {
    LocalPlayer p=mc.player;
    if(o.has("cmd")){ JsonObject q=new JsonObject(); q.addProperty("out",cmd(mc,o.get("cmd").getAsString())); send(q); return false; }
    if(o.has("grid")){ JsonObject q=new JsonObject(); q.addProperty("out",grid(mc,arr(o.get("grid")))); send(q); return false; }
    if(o.has("findb")){ JsonObject q=new JsonObject(); double[] v=arr(o.get("box")); String w=o.get("findb").getAsString(); var sv=mc.getSingleplayerServer(); JsonArray z=new JsonArray(); try{ sv.submit(()->{ var m=new net.minecraft.core.BlockPos.MutableBlockPos(); for(int x=(int)v[0];x<=v[3];x++) for(int y=(int)v[1];y<=v[4];y++) for(int k=(int)v[2];k<=v[5];k++){ m.set(x,y,k); var t=sv.overworld().getBlockState(m); if(t.isAir()) continue; String n=BuiltInRegistries.BLOCK.getKey(t.getBlock()).getPath(); if(n.matches(w)) z.add(n+" "+x+" "+y+" "+k+" "+t.getValues().values()); } }).get(60,TimeUnit.SECONDS); }catch(Exception e){ z.add(""+e); } q.add("out",z); send(q); return false; }
    if(o.has("save")){ var sv=mc.getSingleplayerServer(); JsonObject q=new JsonObject(); try{ q.addProperty("out",""+sv.submit(()->sv.saveEverything(true,true,true)).get(60,TimeUnit.SECONDS)); }catch(Exception e){ q.addProperty("out",""+e); } send(q); return false; }
    if(o.has("state")){ send(state(mc)); return false; }
    if(o.has("virt")){ setVirt(o.get("virt").getAsBoolean()); fps=d(o,"fps",fps); }
    if(o.has("norender")) ((MxMc)mc).filmNoRender(o.get("norender").getAsBoolean());
    if(o.has("rec")){ stopRec(); String f=o.get("rec").getAsString(); if(!f.isEmpty()) startRec(mc,f,d(o,"crf",16)); }
    if(o.has("hud")) mc.options.hideGui=!o.get("hud").getAsBoolean();
    if(o.has("f5")) mc.options.setCameraType(CameraType.values()[o.get("f5").getAsInt()]);
    if(o.has("keys")&&p!=null){ String k=" "+o.get("keys").getAsString()+" "; for(String n:KN) { boolean on=k.contains(" "+n+" "); KeyMapping m=km(mc,n); if(m.isDown()!=on) m.setDown(on); } }
    if(o.has("tap")) for(String n:o.get("tap").getAsString().split(" ")) if(!n.isEmpty()) ((MxKey)km(mc,n)).filmClicks(((MxKey)km(mc,n)).filmClicks()+1);
    if(o.has("slot")&&p!=null) p.getInventory().setSelectedSlot(o.get("slot").getAsInt());
    if(o.has("om")) om=d(o,"om",9); if(o.has("shake")) shake=d(o,"shake",0);
    if(o.has("look")){ JsonElement e=o.get("look"); lent=-1; lpt=null; look=true; if(e.isJsonNull()) look=false; else { double[] v=arr(e); ty=v[0]; tp=v[1]; } }
    if(o.has("at")){ double[] v=arr(o.get("at")); lpt=v; lent=-1; look=true; }
    if(o.has("ent")){ lent=o.get("ent").getAsInt(); lofy=d(o,"ey",1.3); lpt=null; look=true; }
    if(o.has("snap")&&p!=null){ double[] v=arr(o.get("snap")); p.setYRot((float)v[0]); p.setXRot((float)v[1]); p.yRotO=(float)v[0]; p.xRotO=(float)v[1]; vy=vp=0; ty=v[0]; tp=v[1]; }
    if(o.has("cam")){ if(o.get("cam").isJsonNull()){ if(free){ free=false; cp0=cp1=null; mc.options.setCameraType(CameraType.FIRST_PERSON);} } else { JsonObject c=o.getAsJsonObject("cam"); double[] q=arr(c.get("p")), l=arr(c.get("a")); boolean cut=!free||c.has("cut"); cp0=cut?q:cp1; ca0=cut?l:ca1; cp1=q; ca1=l; free=true; if(mc.options.getCameraType().isFirstPerson()) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK); } }
    if(o.has("mouse")){ if(o.get("mouse").isJsonNull()) mouse=false; else { double[] v=arr(o.get("mouse")); double g=mc.getWindow().getGuiScale(); mtx=v[0]*g; mty=v[1]*g; if(!mouse){ mouse=true; mx=mc.getWindow().getWidth()/2.0; my=mc.getWindow().getHeight()/2.0; } if(v.length>2) mom=v[2]; } }
    if(o.has("btn")){ double[] v=arr(o.get("btn")); int md=v.length>1?(int)v[1]:0; pushMouse(mc); btn(mc,(int)v[0],1,md); btn(mc,(int)v[0],0,md); }
    if(o.has("key")&&mc.screen!=null) mc.screen.keyPressed(new KeyEvent(o.get("key").getAsInt(),0,0));
    if(o.has("scroll")&&mc.screen!=null) mc.screen.mouseScrolled(mx/mc.getWindow().getGuiScale(),my/mc.getWindow().getGuiScale(),0,o.get("scroll").getAsDouble());
    if(o.has("close")&&mc.screen!=null){ mc.screen.onClose(); }
    if(o.has("noswap")) noswap=o.get("noswap").getAsBoolean(); if(o.has("vig")) mc.options.vignette().set(o.get("vig").getAsBoolean());
    if(o.has("rd")) mc.options.renderDistance().set(o.get("rd").getAsInt()); if(o.has("size")){ double[] v=arr(o.get("size")); org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().handle(),(int)v[0],(int)v[1]); }
    if(o.has("fov")) mc.options.fov().set(o.get("fov").getAsInt()); if(o.has("gui")){ mc.options.guiScale().set(o.get("gui").getAsInt()); mc.resizeDisplay(); }
    if(o.has("quit")) mc.stop();
    return o.has("go");
  }
  static void send(JsonObject o) throws IOException { out.write(G.toJson(o)); out.write("\n"); out.flush(); }
  public static void tick(Minecraft mc){
    if(sock==null) return; if(mc.screen==null) ((MxMouse)mc.mouseHandler).filmGrab(true);
    try{ send(state(mc)); while(true){ String l=in.readLine(); if(l==null) throw new EOFException(); if(handle(mc,JsonParser.parseString(l).getAsJsonObject())) break; } if(((MxMc)mc).filmNoRender()) preRender(mc,1f); }
    catch(IOException e){ System.out.println("[film] driver gone"); try{sock.close();}catch(Exception x){} sock=null; }
    catch(Exception e){ e.printStackTrace(); }
  }
  static void pushMouse(Minecraft mc){ if(mouse){ MxMouse m=(MxMouse)mc.mouseHandler; m.filmX(mx); m.filmY(my); } }
  // ---------- every frame
  static Thread st;
  public static void frameStart(Minecraft mc){
    if(!virt) return; IntegratedServer sv=mc.getSingleplayerServer();
    if(sv!=null&&!sv.isPaused()&&sv.isRunning()&&mc.level!=null){ MxServer m=(MxServer)sv; long lim=System.nanoTime()+8_000_000_000L; while(!(m.filmWait()&&m.filmNext()>now)&&System.nanoTime()<lim){ LockSupport.unpark(sv.getRunningThread()); LockSupport.parkNanos(200_000); } }
    now+=(long)(1e9/(((MxMc)mc).filmNoRender()?20:fps)); if(rec!=null) frame++;
    if(sv!=null) LockSupport.unpark(sv.getRunningThread());
  }
  static double wrap(double a){ a%=360; if(a>=180) a-=360; if(a<-180) a+=360; return a; }
  static double nt=0;
  public static void preRender(Minecraft mc,float pt){
    double dt=virt?1.0/(((MxMc)mc).filmNoRender()?20:fps):0.03; nt+=dt; LocalPlayer p=mc.player;
    if(mouse&&mc.screen!=null){ double k=1-Math.exp(-mom*dt); mx+=(mtx-mx)*k; my+=(mty-my)*k; pushMouse(mc); }
    if(p==null||mc.screen!=null||mc.isPaused()||!look||p.isDeadOrDying()) return;
    double Y=ty,P=tp; Vec3 e=p.getEyePosition(pt); double[] q=lpt;
    if(lent>=0){ Entity t=mc.level.getEntity(lent); if(t!=null){ Vec3 v=t.getPosition(pt); q=new double[]{v.x,v.y+lofy*(t.isCrouching()?0.8:1),v.z}; } }
    if(q!=null){ double dx=q[0]-e.x,dy=q[1]-e.y,dz=q[2]-e.z,h=Math.sqrt(dx*dx+dz*dz); if(h>0.25) Y=Math.toDegrees(Math.atan2(-dx,dz)); else Y=p.getYRot(); P=-Math.toDegrees(Math.atan2(dy,h)); }
    if(shake>0){ Y+=shake*(Math.sin(nt*1.9)+0.6*Math.sin(nt*4.3+1)+0.3*Math.sin(nt*9.1+2)); P+=0.7*shake*(Math.sin(nt*1.4+3)+0.6*Math.sin(nt*3.7)+0.3*Math.sin(nt*8.3+1)); }
    P=Math.max(-89.5,Math.min(89.5,P)); double cy=p.getYRot(),cx=p.getXRot(),sy=0,sx=0; int n=8; double h=dt/n; for(int i=0;i<n;i++){ double ey=wrap(Y-(cy+sy)),ex=P-(cx+sx); vy+=(om*om*ey-2*om*vy)*h; vp+=(om*om*ex-2*om*vp)*h; sy+=vy*h; sx+=vp*h; }
    // a real mouse only moves in small steps
    double g=0.03; p.turn(Math.round(sy/g)*g/0.15,Math.round(sx/g)*g/0.15); 
  }
  public static void camera(Camera c,float pt){ if(!free||cp1==null) return; MxCamera m=(MxCamera)c; double k=pt; double x=cp0[0]+(cp1[0]-cp0[0])*k,y=cp0[1]+(cp1[1]-cp0[1])*k,z=cp0[2]+(cp1[2]-cp0[2])*k; m.filmDet(true); m.filmRot((float)(ca0[0]+wrap(ca1[0]-ca0[0])*k),(float)(ca0[1]+(ca1[1]-ca0[1])*k)); m.filmPos(x,y,z); }
  // ---------- picture and sound out
  static OutputStream rec,aud; static Process ff; static BlockingQueue<byte[]> full,empty; static Thread wr; static ByteBuffer px; static byte[] flat;
  static void startRec(Minecraft mc,String f,double crf) throws IOException { int w=mc.getWindow().getWidth(),h=mc.getWindow().getHeight(); frame=0;
    ff=new ProcessBuilder("ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",w+"x"+h,"-r",""+fps,"-i","-","-vf","vflip","-c:v","libx264","-preset","superfast","-tune","fastdecode","-crf",""+crf,"-g","60","-pix_fmt","yuv420p","-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f+".mkv").redirectErrorStream(true).redirectOutput(new File(f+".log")).start();
    aud=new BufferedOutputStream(new FileOutputStream(f+".s16"),1<<16); aerr=0; px=org.lwjgl.BufferUtils.createByteBuffer(w*h*4); full=new ArrayBlockingQueue<>(3); empty=new ArrayBlockingQueue<>(3); for(int i=0;i<3;i++) empty.add(new byte[w*h*4]);
    OutputStream o=ff.getOutputStream(); wr=new Thread(()->{ try{ while(true){ byte[] b=full.take(); if(b.length==0) break; o.write(b); empty.put(b);} o.close(); }catch(Exception e){ e.printStackTrace(); } },"film-write"); wr.start(); rec=o; }
  static void stopRec(){ if(rec==null) return; try{ full.put(new byte[0]); wr.join(); ff.waitFor(); aud.close(); }catch(Exception e){ e.printStackTrace(); } rec=null; }
  static final String[] CUR={"X..........","XX.........","X#X........","X##X.......","X###X......","X####X.....","X#####X....","X######X...","X#######X..","X########X.","X#####XXXXX","X##X##X....","X#X.X##X...","XX..X##X...","X....X##X..",".....X##X..","......XX..."};
  static void cursor(byte[] b,int w,int h){ int s=Math.max(1,(int)Math.round(h/720.0*1.25)); int x0=(int)mx,y0=(int)my; for(int r=0;r<CUR.length;r++) for(int c=0;c<11;c++){ char k=CUR[r].charAt(c); if(k=='.') continue; byte v=(byte)(k=='X'?0:255); for(int i=0;i<s;i++) for(int j=0;j<s;j++){ int x=x0+c*s+j,y=h-1-(y0+r*s+i); if(x<0||y<0||x>=w||y>=h) continue; int q=(y*w+x)*4; b[q]=b[q+1]=b[q+2]=v; } } }
  public static void frameEnd(Minecraft mc){
    audio(); if(rec==null||((MxMc)mc).filmNoRender()) return;
    try{ int w=mc.getWindow().getWidth(),h=mc.getWindow().getHeight(); byte[] b=empty.take(); if(b.length!=w*h*4){ System.out.println("[film] size changed"); return; }
      int rb=GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING),pb=GL11.glGetInteger(GL21.GL_PIXEL_PACK_BUFFER_BINDING),rl=GL11.glGetInteger(GL11.GL_PACK_ROW_LENGTH);
      GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,0); GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0); GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,0); px.clear(); GL11.glReadPixels(0,0,w,h,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,px); px.get(b);
      GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,rb); GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,pb); GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,rl);
      if(mc.screen!=null&&mouse) cursor(b,w,h); full.put(b); }catch(Exception e){ e.printStackTrace(); }
  }
  // game sound is rendered in step with the picture instead of played live
  public static volatile long dev=0; public static volatile boolean ready=false; static final int SR=44100; static double aerr=0; static long last=System.nanoTime(); static ShortBuffer sb=org.lwjgl.BufferUtils.createShortBuffer(SR*2);
  public static long open(){ long d=SOFTLoopback.alcLoopbackOpenDeviceSOFT((CharSequence)null); dev=d; System.out.println("[film] sound device "+d); return d; }
  static void audio(){ if(dev==0||!ready) return; double n; if(virt) n=SR/(((MxMc)Minecraft.getInstance()).filmNoRender()?20.0:fps); else { long t=System.nanoTime(); n=Math.min(SR/2.0,(t-last)*1e-9*SR); last=t; } n+=aerr; int k=(int)n; aerr=n-k; if(k<=0) return; sb.clear(); SOFTLoopback.alcRenderSamplesSOFT(dev,sb,k);
    if(rec!=null&&!((MxMc)Minecraft.getInstance()).filmNoRender()) try{ byte[] b=new byte[k*4]; ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer().put(sb.slice(0,k*2)); aud.write(b); }catch(IOException e){ e.printStackTrace(); } }
}
