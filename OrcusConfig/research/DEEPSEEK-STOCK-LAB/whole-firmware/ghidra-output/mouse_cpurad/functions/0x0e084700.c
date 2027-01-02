
void FUN_0e084700(char *param_1,uint *param_2,undefined4 param_3,undefined4 param_4)

{
  int extraout_r1;
  int iVar1;
  int iVar2;
  code *pcVar3;
  code *extraout_r2;
  uint uVar4;
  uint *puVar5;
  uint uVar6;
  
  FUN_0e085d48(param_2 + 0x34);
  if (*param_1 == '\x01') {
    iVar2 = -6;
  }
  else {
    iVar2 = 0;
  }
  uVar6 = *param_2;
  *param_2 = uVar6 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar6 & 0x200) != 0) {
    puVar5 = param_2 + 7;
    iVar1 = iVar2;
    for (uVar4 = 0; (int)uVar4 < (int)(uint)(byte)param_2[6]; uVar4 = uVar4 + 1) {
      if (((int)((param_2[1] >> (uVar4 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = (code *)puVar5[7], pcVar3 != (code *)0x0)) {
        if (iVar2 < 0) {
          *param_2 = *param_2 & ~(1 << (uVar4 & 0xff));
        }
        puVar5[7] = 0;
        (*pcVar3)(puVar5,iVar2);
        iVar1 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      puVar5 = puVar5 + 9;
    }
    if ((uVar6 & 0x100) != 0) {
      FUN_0e07da7c(param_2 + 2,iVar1,pcVar3,param_4);
      return;
    }
  }
  return;
}

