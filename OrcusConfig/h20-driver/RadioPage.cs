using System;
using System.Windows.Forms;

namespace OrcusH20Config {
    sealed partial class DriverForm {
        RadioPair radio;
        bool radioLoaded;
        static string Frequencies(byte[] values) {
            foreach (int value in values) if (value<2 || value>80) return "等待建链";
            return String.Join("   ·   ", Array.ConvertAll(values, v => (2400+v).ToString()))+" MHz";
        }
        static string DescribeTable(byte[] values) {
            switch (RadioPair.Mode(values)) {
                case 0: return "原厂自动跳频";
                case 1: return "固定在 "+(2400+values[0])+" MHz";
                default: return Frequencies(values);
            }
        }
        TabPage BuildRadio() {
            var p=new TabPage("Wireless · 无线频点");
            p.BackColor=Theme.Bg;
            LabelAt(p,"Crystal 8K   /   接收器频表",42,19,334,24);
            var read=ButtonAt(p,"读取接收器",487,16,120,29);
            LabelAt(p,"已保存",42,61,105,21);
            LabelAt(p,"当前数据频表",42,89,105,21);
            LabelAt(p,"连接锚点",42,117,105,21);
            var saved=LabelAt(p,"—",156,61,470,21);
            var active=LabelAt(p,"—",156,89,470,21);
            var anchors=LabelAt(p,"—",156,117,470,21);
            LabelAt(p,"下次连接",42,171,105,23);
            var mode=ComboAt(p,156,169,224,24);
            mode.Items.AddRange(new object[]{"原厂自动跳频","固定数据频点","自定义五频跳频"});
            var fields=new NumericUpDown[5];
            int[] presets={2425,2454,2475,2407,2439};
            for (int i=0;i<5;i++) {
                int x=42+116*i;
                LabelAt(p,"频点 "+(i+1)+" · MHz",x,212,105,21);
                var n=new NumericUpDown();
                n.SetBounds(x,237,98,24);
                n.Minimum=2403; n.Maximum=2480; n.Value=presets[i];
                fields[i]=n; p.Controls.Add(n);
            }
            var note=LabelAt(p,"",42,270,570,44);
            var save=ButtonAt(p,"保存到接收器",42,326,155,33);
            var status=LabelAt(p,"需要 Crystal R45。",42,370,573,57);
            status.Font=new System.Drawing.Font("Microsoft YaHei UI",9);
            Action refresh=delegate {
                int k=mode.SelectedIndex;
                mode.Enabled=radio!=null;
                for (int i=0;i<5;i++) fields[i].Enabled=radio!=null && (k==2 || (k==1 && i==0));
                save.Enabled=radio!=null && !preview;
                note.Text=k==0 ? "恢复原厂选频策略。保存后重新连接鼠标生效，无需重新刷写。" :
                    (k==1 ? "仅使用频点 1。连接锚点仍由原厂管理。" : "填写五个不同的频点，按输入顺序跳频。")+
                    "每个频点与两个锚点均需相距至少 3 MHz。";
            };
            mode.SelectedIndexChanged+=delegate { refresh(); };
            mode.SelectedIndex=0;
            Action<bool> exchange=delegate(bool write) {
                try {
                    byte[] target=null;
                    if (write) {
                        target=new byte[5];
                        int k=mode.SelectedIndex;
                        if (k!=0) for (int i=0;i<5;i++) target[i]=(byte)(fields[k==1 ? 0 : i].Value-2400);
                        try {
                            if (RadioPair.Mode(target)!=k) throw new ArgumentException("五频模式需要五个不同的频点");
                            RadioPair.Validate(target,radio.Anchors);
                        } catch (Exception ex) { status.Text=ex.Message; status.ForeColor=Theme.Warn; return; }
                    }
                    status.Text=write ? "正在保存并读回校验…" : "正在读取接收器…";
                    status.Refresh();
                    radio=preview ? new RadioPair { Saved=new byte[]{25,54,75,7,39},Active=new byte[]{25,54,75,7,39},Anchors=new byte[]{11,61},Origin=1 } :
                        RadioPair.ReadOrSave(radio,target);
                    saved.Text=DescribeTable(radio.Saved);
                    active.Text=Frequencies(radio.Active);
                    anchors.Text=Frequencies(radio.Anchors);
                    mode.SelectedIndex=RadioPair.Mode(radio.Saved);
                    for (int i=0;i<5;i++) fields[i].Value=mode.SelectedIndex==2 || (mode.SelectedIndex==1 && i==0) ?
                        2400+radio.Saved[i] : presets[i];
                    bool applied=mode.SelectedIndex==0 ? radio.Origin==0 : radio.Origin==1 && RadioPair.Equal(radio.Active,radio.Saved);
                    status.ForeColor=radio.Origin==2 && !write ? Theme.Warn : Theme.Ok;
                    status.Text=preview ? "离线预览 · 不会访问接收器" :
                        write ? "已保存并读回校验。重新连接鼠标后生效，接收器断电后保留。" :
                        radio.Active[0]==0 ? "R45 · 已读取接收器，等待鼠标建链。" :
                        applied ? "R45 · 当前频表与已保存策略一致。修改后点击「保存到接收器」。" :
                        radio.Origin==2 ? "最近一次建链与锚点冲突，已回退到原厂频表。请调整后保存并重连。" :
                        "已保存的频表等待下次连接生效。";
                } catch (Exception ex) {
                    radio=null; saved.Text=active.Text=anchors.Text="—";
                    status.ForeColor=Theme.Warn;
                    status.Text=(write ? "未确认保存结果，请重新读取。 " : "")+ex.Message;
                } finally { refresh(); }
            };
            read.Click+=delegate { exchange(false); };
            save.Click+=delegate { exchange(true); };
            tabs.SelectedIndexChanged+=delegate {
                bool selected=tabs.SelectedTab==p;
                if (btnApply!=null) btnApply.Visible=!selected;
                btnFactory.Visible=btnReload.Visible=!selected;
                if (lblStatus!=null) lblStatus.Visible=!selected;
                if (selected && !radioLoaded) { radioLoaded=true; exchange(false); }
            };
            return p;
        }
    }
}
