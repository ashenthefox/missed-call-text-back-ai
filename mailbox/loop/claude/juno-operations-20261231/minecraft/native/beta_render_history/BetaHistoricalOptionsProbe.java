import java.util.Locale;
/** Native historical options labels/material identities only; no Minecraft instance, settings-file writes or GL. */
public class BetaHistoricalOptionsProbe {
 public static void main(String[] args){
  kv options=new kv();int def=options.e;System.out.println("OPTIONS_DEFAULT,"+def);
  if(def!=0)throw new IllegalStateException("unexpected default");
  for(int i=0;i<4;i++){options.e=i;System.out.printf(Locale.ROOT,"OPTION_LABEL,%d,%s%n",i,options.c(ht.e));}
  for(int id=8;id<=11;id++){ln m=uu.m[id].bA;System.out.printf("MATERIAL_ROW,%d,%s,%s%n",id,m==ln.g,m==ln.h);}
 }
}
