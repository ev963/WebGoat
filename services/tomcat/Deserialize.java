import java.io.FileInputStream;
import java.io.ObjectInputStream;

public class Deserialize {

    public static void main(String[] args) throws Exception {

        if (args.length != 1) {
            System.out.println("Usage: java Deserialize <file>");
            return;
        }

        String filename = args[0];

        FileInputStream fis = new FileInputStream(filename);
        ObjectInputStream ois = new ObjectInputStream(fis);

        Object obj = ois.readObject();

        ois.close();
        fis.close();

        System.out.println("Deserialized object:");
        System.out.println(obj);
        System.out.println("Class: " + obj.getClass().getName());
    }
}
