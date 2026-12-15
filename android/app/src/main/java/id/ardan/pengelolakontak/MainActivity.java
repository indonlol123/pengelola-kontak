package id.ardan.pengelolakontak;
import android.app.*;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.text.*;
import android.widget.*;
import org.json.*;

public class MainActivity extends Activity {
    Ui ui;JSONArray data=new JSONArray();String query="";
    protected void onCreate(Bundle b){super.onCreate(b);ui=new Ui(this,Color.rgb(3,105,161));
      getWindow().setStatusBarColor(ui.bg);getWindow().setNavigationBarColor(ui.bg);load();render();}
    void load(){try{data=new JSONArray(getSharedPreferences("data",MODE_PRIVATE).getString("items","[]"));}catch(Exception e){data=new JSONArray();}}
    void save(){getSharedPreferences("data",MODE_PRIVATE).edit().putString("items",data.toString()).apply();}
    void render(){LinearLayout c=ui.column();ui.header(c,"@","Kontak","Tersimpan lokal, tanpa izin kontak sistem");
      EditText search=ui.input("Cari nama atau nomor",InputType.TYPE_CLASS_TEXT);search.setText(query);search.setSelection(query.length());
      search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int a,int b,int d){}
        public void onTextChanged(CharSequence s,int a,int b,int d){query=s.toString();renderListOnly(c);}
        public void afterTextChanged(Editable s){}});
      ui.add(c,search);ui.space(c,16);
      LinearLayout list=ui.column();list.setTag("list");c.addView(list);fillList(list);
      Button fab=ui.fab("Tambah kontak");fab.setOnClickListener(v->addDialog());setContentView(ui.screen(c,fab));}
    void renderListOnly(LinearLayout c){for(int i=0;i<c.getChildCount();i++)if("list".equals(c.getChildAt(i).getTag()))fillList((LinearLayout)c.getChildAt(i));}
    void fillList(LinearLayout list){list.removeAllViews();int shown=0;
      for(int i=0;i<data.length();i++){JSONObject o=data.optJSONObject(i);
        String hay=(o.optString("name")+" "+o.optString("phone")+" "+o.optString("group")).toLowerCase();
        if(!query.isEmpty()&&!hay.contains(query.toLowerCase()))continue;shown++;
        String name=o.optString("name");String initial=name.isEmpty()?"?":name.substring(0,1).toUpperCase();
        LinearLayout row=ui.listRow(initial,name,o.optString("group","Lainnya"),o.optString("phone"),ui.muted);
        final int idx=i;row.setOnClickListener(v->{String phone=o.optString("phone").replaceAll("[^0-9+]","");
          if(!phone.isEmpty())startActivity(new Intent(Intent.ACTION_DIAL,Uri.parse("tel:"+phone)));});
        row.setOnLongClickListener(v->{confirmDelete(idx);return true;});ui.add(list,row,8);}
      if(shown==0)ui.add(list,ui.empty("Kontak tidak ditemukan","Coba kata kunci lain atau tambah kontak baru."));
      else{TextView hint=ui.text("Ketuk untuk menelepon. Tekan lama untuk menghapus.",12,ui.muted,false);ui.add(list,hint,12);}}
    void addDialog(){LinearLayout f=ui.column();f.setPadding(ui.dp(20),ui.dp(8),ui.dp(20),0);
      EditText name=ui.input("Nama",InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_CAP_WORDS);
      EditText phone=ui.input("Nomor HP",InputType.TYPE_CLASS_PHONE);
      EditText email=ui.input("Email, boleh kosong",InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS);
      Spinner group=new Spinner(this);group.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,
        new String[]{"Keluarga","Teman","Kerja","Lainnya"}));group.setBackground(ui.shape(ui.surface2,12));group.setPadding(ui.dp(12),0,ui.dp(12),0);
      f.addView(name);ui.space(f,10);f.addView(phone);ui.space(f,10);f.addView(email);ui.space(f,10);
      f.addView(group,new LinearLayout.LayoutParams(-1,ui.dp(52)));
      new AlertDialog.Builder(this).setTitle("Kontak baru").setView(f).setNegativeButton("Batal",null)
        .setPositiveButton("Simpan",(d,w)->{if(name.getText().toString().trim().isEmpty()){ui.toast("Nama belum diisi");return;}
          try{JSONObject o=new JSONObject();o.put("name",name.getText().toString().trim());o.put("phone",phone.getText().toString().trim());
            o.put("email",email.getText().toString().trim());o.put("group",group.getSelectedItem().toString());
            data.put(o);save();render();}catch(Exception ignored){}}).show();}
    void confirmDelete(int i){new AlertDialog.Builder(this).setTitle("Hapus kontak?")
      .setMessage(data.optJSONObject(i).optString("name")).setNegativeButton("Batal",null)
      .setPositiveButton("Hapus",(d,w)->{data.remove(i);save();render();}).show();}
}
