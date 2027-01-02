
void FUN_0e07ef18(byte *param_1,int param_2,undefined4 param_3)

{
  byte bVar1;
  byte *pbVar2;
  undefined4 uVar3;
  int iVar4;
  int local_c;
  
  if (((*DAT_0e07ef80 != '\0') && (param_1 != (byte *)0x0)) && (param_2 != 0)) {
    local_c = param_2;
    FUN_0e087df4(DAT_0e07ef84,0,param_3,*DAT_0e07ef80,param_1);
    pbVar2 = DAT_0e07ef8c;
    *DAT_0e07ef88 = param_1[1];
    bVar1 = *param_1;
    *pbVar2 = ~(bVar1 >> 5) & 1;
    pbVar2 = DAT_0e07ef90;
    *DAT_0e07ef90 = bVar1 >> 7;
    pbVar2[1] = (byte)((*param_1 & 0xf) >> 3);
    *(undefined2 *)(pbVar2 + 2) = *(undefined2 *)(param_1 + 2);
    *(undefined2 *)(pbVar2 + 4) = *(undefined2 *)(param_1 + 4);
    uVar3 = DAT_0e07ef98;
    if (*DAT_0e07ef94 != 0) {
      local_c = 0xff;
      while (iVar4 = FUN_0e087df0(uVar3,&local_c,0,0), iVar4 != 0) {
        thunk_FUN_0e085686(uVar3);
      }
    }
  }
  return;
}

