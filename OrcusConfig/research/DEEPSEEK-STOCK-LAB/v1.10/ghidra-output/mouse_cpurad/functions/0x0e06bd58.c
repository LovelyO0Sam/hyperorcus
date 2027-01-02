
void FUN_0e06bd58(int param_1,int param_2,char *param_3)

{
  char cVar1;
  uint *puVar2;
  undefined4 uVar3;
  byte bVar4;
  undefined1 uVar5;
  int iVar6;
  byte extraout_r3;
  byte extraout_r3_00;
  byte extraout_r3_01;
  byte local_5c;
  undefined1 local_5b;
  undefined2 local_5a;
  char local_58;
  char local_57;
  char local_56;
  char local_55;
  char local_54;
  
  puVar2 = DAT_0e06be90;
  cVar1 = *param_3;
  if (param_1 != 1) goto LAB_0e06bdb8;
  if (param_2 == 1) {
    if ((byte)(cVar1 - 0x10U) < 2) goto LAB_0e06bdb8;
    *DAT_0e06be90 = *DAT_0e06be90 | 1 << (uint)(byte)(cVar1 - 1);
    iVar6 = FUN_0e06fff0();
    if (iVar6 == 1) {
      iVar6 = thunk_FUN_23003f48();
      if (iVar6 != 7) {
        FUN_0e08037c(puVar2);
        bVar4 = FUN_0e08037c(DAT_0e06be94);
        local_5a = CONCAT11(local_5a._1_1_,extraout_r3 | bVar4);
        thunk_FUN_23003fd0(7,&local_5c);
      }
      goto LAB_0e06bdb8;
    }
    iVar6 = FUN_0e06fff0();
    if (iVar6 != 0) goto LAB_0e06bdb8;
    FUN_0e08037c(puVar2);
    local_5c = FUN_0e08037c(DAT_0e06be94);
    local_5c = extraout_r3_00 | local_5c;
  }
  else {
    if ((byte)(cVar1 - 0x10U) < 2) goto LAB_0e06bdb8;
    *DAT_0e06be90 = *DAT_0e06be90 & ~(1 << (uint)(byte)(cVar1 - 1));
    iVar6 = FUN_0e06fff0();
    if (iVar6 == 1) {
      iVar6 = thunk_FUN_23003f48();
      if (iVar6 != 7) {
        uVar5 = FUN_0e08037c(puVar2);
        local_5a = CONCAT11(local_5a._1_1_,uVar5);
        thunk_FUN_23003fd0(7,&local_5c);
      }
      FUN_0e06d69c();
      goto LAB_0e06bdb8;
    }
    iVar6 = FUN_0e06fff0();
    if (iVar6 != 0) goto LAB_0e06bdb8;
    FUN_0e08037c(puVar2);
    local_5c = FUN_0e08037c(DAT_0e06be94);
    local_5c = extraout_r3_01 | local_5c;
  }
  FUN_0e06dfac(2,&local_5c,1);
LAB_0e06bdb8:
  uVar3 = DAT_0e06be98;
  local_5a = 0;
  local_58 = *param_3;
  local_5b = (undefined1)param_1;
  local_57 = param_3[1];
  local_5c = (byte)param_2;
  local_56 = param_3[2];
  local_55 = param_3[3];
  local_54 = param_3[4];
  while (iVar6 = FUN_0e07d418(uVar3,&local_5c,0,0), iVar6 != 0) {
    FUN_0e085686(uVar3);
  }
  return;
}

