
void FUN_0e068cc8(void)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  undefined4 uVar7;
  undefined1 *puVar8;
  undefined1 *puVar9;
  undefined1 auStack_cc [84];
  int local_78;
  char local_74;
  char local_73;
  char local_72;
  undefined1 auStack_70 [72];
  ushort local_28;
  
  FUN_0e08596a(DAT_0e068db4,DAT_0e068db0);
  puVar1 = DAT_0e068dbc;
  FUN_0e080308(DAT_0e068db8);
  FUN_0e07ffb0(DAT_0e068dc0);
  uVar2 = DAT_0e068dc4;
  *puVar1 = 1;
  FUN_0e07ffb0(uVar2);
  uVar2 = DAT_0e068dc8;
  puVar1[1] = 1;
  FUN_0e07ffb0(uVar2);
  puVar1[2] = 1;
  iVar4 = (*(code *)**(undefined4 **)(DAT_0e068dcc + 8))(DAT_0e068dcc,DAT_0e068dd0,&local_78,0x60);
  if ((((iVar4 == 0) && (local_78 == DAT_0e068e00)) && (local_74 == '\x01')) &&
     (((local_73 == '\x03' && (local_72 == '\x18')) &&
      (uVar5 = FUN_0e08060a(&local_78,0x50,0), uVar5 == local_28)))) {
    puVar9 = auStack_70;
    iVar4 = 0;
    puVar8 = auStack_cc;
    do {
      iVar6 = FUN_0e0802a0(puVar8,puVar9);
      if (iVar6 == 0) goto LAB_0e068d0a;
      iVar4 = iVar4 + 1;
      puVar8 = puVar8 + 0x1c;
      puVar9 = puVar9 + 0x18;
    } while (iVar4 != 3);
    FUN_0e088668(DAT_0e068dc0,auStack_cc,0x54);
  }
LAB_0e068d0a:
  uVar7 = *puVar1;
  *DAT_0e068dd4 = 0;
  uVar3 = DAT_0e068ddc;
  uVar2 = DAT_0e068dc0;
  *DAT_0e068dd8 = uVar7;
  FUN_0e06863c(uVar3,uVar2);
  *DAT_0e068de0 = 0;
  *DAT_0e068de4 = 100;
  *DAT_0e068de8 = 1;
  *DAT_0e068dec = 0;
  *DAT_0e068df0 = 0;
  *DAT_0e068df4 = 0;
  FUN_0e068a90();
  *DAT_0e068df8 = 0;
  *DAT_0e068dfc = 0;
  FUN_0e068a5c();
  return;
}

