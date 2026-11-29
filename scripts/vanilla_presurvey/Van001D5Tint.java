package van001;
import java.lang.reflect.*;
import java.nio.file.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
public class Van001D5Tint {
    public static void main(String[] args)throws Exception{
        BufferedImage im=ImageIO.read(Path.of("1.21.11/assets/minecraft/textures/colormap/grass.png").toFile());
        if(im.getWidth()!=256||im.getHeight()!=256)throw new IllegalStateException("colormap");
        Class<?> grass=Class.forName("dwm");grass.getDeclaredMethod("a",int[].class).invoke(null,(Object)im.getRGB(0,0,256,256,null,0,256));
        Class<?> block=Class.forName("ggr"),state=Class.forName("eoh",false,block.getClassLoader()),world=Class.forName("dvq",false,block.getClassLoader()),pos=Class.forName("is",false,block.getClassLoader());
        for(String n:new String[]{"b","d","e","g","h","i","j","k","l","m","n"}){
            Method f=block.getDeclaredMethod(n,state,world,pos,int.class);f.setAccessible(true);
            for(int idx=0;idx<3;idx++){
                int value=(int)f.invoke(null,null,null,null,idx);
                System.out.println("TINT\t"+n+"\t"+idx+"\t"+Integer.toUnsignedString(value));
            }
        }
    }
}
