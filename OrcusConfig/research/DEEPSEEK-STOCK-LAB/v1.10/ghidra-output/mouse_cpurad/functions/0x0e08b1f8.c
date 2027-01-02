
void FUN_0e08b1f8(int param_1,int param_2,uint param_3,byte *param_4)

{
  undefined4 uVar1;
  uint *puVar2;
  undefined1 *puVar3;
  byte bVar4;
  undefined1 uVar5;
  int iVar6;
  byte extraout_r3;
  byte extraout_r3_00;
  byte extraout_r3_01;
  byte local_65;
  byte local_64;
  undefined1 local_63;
  undefined2 local_62;
  int local_60;
  byte local_5c;
  
  puVar2 = DAT_0e08b3c8;
  bVar4 = *param_4;
  if (param_2 == 1) {
    if (1 < (byte)(bVar4 - 0x10)) {
      if (param_1 == 1) {
        *DAT_0e08b3c8 = *DAT_0e08b3c8 | 1 << (uint)(byte)(bVar4 - 1);
        iVar6 = thunk_FUN_0e06fff0();
        if (iVar6 == 1) {
          iVar6 = FUN_0e08c950();
          if (iVar6 != 7) {
            thunk_FUN_0e08037c(puVar2);
            bVar4 = thunk_FUN_0e08037c(DAT_0e08b3cc);
            local_62 = CONCAT11(local_62._1_1_,extraout_r3 | bVar4);
            FUN_0e08c9d8(7,&local_64);
          }
        }
        else {
          iVar6 = thunk_FUN_0e06fff0();
          if (iVar6 == 0) {
            thunk_FUN_0e08037c(puVar2);
            local_65 = thunk_FUN_0e08037c(DAT_0e08b3cc);
            local_65 = extraout_r3_00 | local_65;
            local_60 = thunk_FUN_0e06ea64(1);
            if (local_60 == 0) {
              local_63 = 0;
              local_62 = 0;
              local_64 = local_65;
              thunk_FUN_0e06eaac(&local_64,8);
              thunk_FUN_0e06df8c(local_65);
            }
            else {
              thunk_FUN_0e06dfac(2,&local_65,1);
            }
          }
        }
      }
      *DAT_0e08b3c4 = (ushort)(1 << (param_3 & 0xff)) | *DAT_0e08b3c4;
      if (1 < *param_4 - 0x10) goto LAB_0e08b222;
    }
    puVar3 = DAT_0e08b3d0;
    if (*(char *)(DAT_0e08b3bc + 1) == '\0') {
      *(undefined1 *)(DAT_0e08b3bc + 1) = 1;
      *puVar3 = 1;
    }
  }
  else {
    if (1 < (byte)(bVar4 - 0x10)) {
      *DAT_0e08b3c8 = *DAT_0e08b3c8 & ~(1 << (uint)(byte)(bVar4 - 1));
      iVar6 = thunk_FUN_0e06fff0();
      if (iVar6 == 1) {
        iVar6 = FUN_0e08c950();
        if (iVar6 != 7) {
          uVar5 = thunk_FUN_0e08037c(puVar2);
          local_62 = CONCAT11(local_62._1_1_,uVar5);
          FUN_0e08c9d8(7,&local_64);
        }
        thunk_FUN_0e06d69c();
      }
      else {
        iVar6 = thunk_FUN_0e06fff0();
        if (iVar6 == 0) {
          thunk_FUN_0e08037c(puVar2);
          local_64 = thunk_FUN_0e08037c(DAT_0e08b3cc);
          local_64 = extraout_r3_01 | local_64;
          thunk_FUN_0e06dfac(2,&local_64,1);
        }
      }
    }
    *DAT_0e08b3c4 = *DAT_0e08b3c4 & ~(ushort)(1 << (param_3 & 0xff));
  }
LAB_0e08b222:
  uVar1 = DAT_0e08b3c0;
  local_63 = (undefined1)param_1;
  local_64 = (byte)param_2;
  local_60 = *(int *)param_4;
  local_62 = (undefined2)param_3;
  local_5c = param_4[4];
  while (iVar6 = thunk_FUN_0e07d418(uVar1,&local_64,0,0), iVar6 != 0) {
    thunk_FUN_0e085686(uVar1);
  }
  thunk_FUN_0e06bf84(*DAT_0e08b3c4,param_2);
  return;
}

