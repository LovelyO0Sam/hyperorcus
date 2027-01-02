
undefined4 FUN_0e08bdec(void)

{
  char *pcVar1;
  undefined1 *puVar2;
  undefined4 extraout_r1;
  undefined4 uVar3;
  
  pcVar1 = DAT_0e08be28;
  if (*DAT_0e08be28 == '\0') {
    uVar3 = 3;
  }
  else {
    FUN_0e08bd5c();
    uVar3 = DAT_0e08be30;
    *DAT_0e08be2c = 0;
    puVar2 = DAT_0e08be34;
    pcVar1[2] = '\0';
    *puVar2 = 0;
    pcVar1[3] = '\x01';
    pcVar1[4] = '\0';
    pcVar1[0x186] = '\0';
    pcVar1[1] = '\0';
    FUN_0e088a1e(uVar3);
    FUN_0e088a1e(DAT_0e08be38,1);
    uVar3 = extraout_r1;
  }
  return uVar3;
}

