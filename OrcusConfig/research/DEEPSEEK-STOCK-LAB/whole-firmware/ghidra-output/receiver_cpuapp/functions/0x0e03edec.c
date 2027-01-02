
void FUN_0e03edec(ushort *param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  code *pcVar2;
  undefined4 local_c;
  undefined4 uStack_8;
  
  pcVar2 = (code *)*DAT_0e03ee3c;
  if ((pcVar2 != (code *)0x0) && (*(char *)(DAT_0e03ee3c + 1) != '\0')) {
    if ((int)((uint)*param_1 << 0x11) < 0) {
      iVar1 = 0;
      local_c = param_2;
    }
    else {
      local_c._2_2_ = (undefined2)((uint)param_2 >> 0x10);
      local_c = (uint)CONCAT21(local_c._2_2_,*(undefined1 *)((int)param_1 + 7)) << 8;
      switch(*param_1) {
      case 0x201:
        iVar1 = 1;
        break;
      case 0x202:
        iVar1 = 2;
        break;
      case 0x203:
        iVar1 = (byte)param_1[3] + 3;
        break;
      case 0x204:
        iVar1 = 5;
        break;
      default:
        goto switchD_0e03ee22_default;
      }
    }
    local_c = CONCAT31(local_c._1_3_,(char)iVar1);
    uStack_8 = param_3;
    (*pcVar2)(&local_c,*(undefined4 *)(param_1 + 1),iVar1,pcVar2,param_1);
  }
switchD_0e03ee22_default:
  return;
}

